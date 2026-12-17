import hashlib
import re

import yaml
from pydantic import TypeAdapter, ValidationError

from animation.agents.illustration.models import Svg
from animation.agents.models import Usage
from animation.agents.script.models import ArtSpec, Script
from animation.pipeline.exceptions import RunNameError, SceneMissingError, SourceInvalidError
from animation.scene.contract import BeatInput, Manifest
from animation.scene.interface import Rendering, SceneSource
from animation.storages.exceptions import ObjectNotFoundError
from animation.storages.interface import FileStorage

RUN_NAME = re.compile(r"[a-z0-9][a-z0-9_-]*")
BEATS = TypeAdapter(dict[str, BeatInput])


class SourceRepository:
    """A scene source: ``scene.py``, ``beats.json``, ``art/*.svg``, ``audio/<beat id>.wav``."""

    def __init__(self, storage: FileStorage, prefix: str = "") -> None:
        self._storage = storage
        self._prefix = prefix

    async def get(self) -> SceneSource:
        try:
            code = (await self._storage.read(f"{self._prefix}scene.py")).decode()
            beats = BEATS.validate_json(await self._storage.read(f"{self._prefix}beats.json"))
        except ObjectNotFoundError as error:
            raise SceneMissingError(error.key) from error
        except (UnicodeDecodeError, ValidationError) as error:
            raise SourceInvalidError(self._prefix or ".", str(error)) from error
        art = {}
        async for info in self._storage.list_objects(f"{self._prefix}art/"):
            name = info.key.removeprefix(f"{self._prefix}art/")
            if name.endswith(".svg"):
                art[name.removesuffix(".svg")] = (await self._storage.read(info.key)).decode()
        audio = {}
        for beat_id in beats:
            key = f"{self._prefix}audio/{beat_id}.wav"
            if RUN_NAME.fullmatch(beat_id) and await self._storage.exists(key):
                audio[beat_id] = await self._storage.read(key)
        beats = {k: beat.model_copy(update={"audio": None}) for k, beat in beats.items()}
        return SceneSource(code=code, beats=beats, art=art, audio=audio)

    async def save(self, source: SceneSource) -> None:
        await self._storage.write(f"{self._prefix}scene.py", source.code.encode())
        beats = BEATS.dump_json(dict(source.beats), indent=1)
        await self._storage.write(f"{self._prefix}beats.json", beats)
        # Files of an earlier build would be read back as part of this one.
        for folder in ("art/", "audio/"):
            old = [o.key async for o in self._storage.list_objects(f"{self._prefix}{folder}")]
            for key in old:
                await self._storage.delete(key)
        for name, svg in source.art.items():
            await self._storage.write(f"{self._prefix}art/{name}.svg", svg.encode())
        for beat_id, audio in source.audio.items():
            await self._storage.write(f"{self._prefix}audio/{beat_id}.wav", audio)


class RunRepository:
    """One folder for each run: the script, the generated source and the finished video."""

    def __init__(self, storage: FileStorage) -> None:
        self._storage = storage

    def source(self, name: str) -> SourceRepository:
        return SourceRepository(self._storage, f"{self.check(name)}/")

    async def has_script(self, name: str) -> bool:
        return await self._storage.exists(f"{self.check(name)}/script.yaml")

    async def load_script(self, name: str) -> Script:
        key = f"{self.check(name)}/script.yaml"
        try:
            return Script.model_validate(yaml.safe_load(await self._storage.read(key)))
        except (ObjectNotFoundError, yaml.YAMLError, ValidationError) as error:
            raise SourceInvalidError(key, str(error)) from error

    async def save_script(self, name: str, script: Script, markdown: str) -> None:
        data = script.model_dump(mode="json")
        text = yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=100)
        await self._storage.write(f"{self.check(name)}/script.yaml", text.encode())
        await self._storage.write(f"{name}/script.md", markdown.encode())

    async def load_drawing(self, name: str, art: ArtSpec) -> Svg | None:
        try:
            data = await self._storage.read(self._drawing_key(name, art))
        except ObjectNotFoundError:
            return None
        return Svg(svg=data.decode())

    async def save_drawing(self, name: str, art: ArtSpec, drawing: Svg) -> None:
        await self._storage.write(self._drawing_key(name, art), drawing.svg.encode())

    def _drawing_key(self, name: str, art: ArtSpec) -> str:
        # A changed description gets a new drawing.
        digest = hashlib.sha256(art.model_dump_json().encode()).hexdigest()[:12]
        return f"{self.check(name)}/drawings/{art.name}-{digest}.svg"

    async def publish(self, name: str, rendering: Rendering, manifest: Manifest) -> None:
        self.check(name)
        await self._storage.write(f"{name}/video.mp4", rendering.video)
        await self._storage.write(f"{name}/subtitles.srt", manifest.srt().encode())
        data = manifest.model_dump_json(indent=1).encode()
        await self._storage.write(f"{name}/manifest.json", data)

    async def append_usage(self, name: str, usage: list[Usage]) -> None:
        key = f"{self.check(name)}/usage.jsonl"
        old = await self._storage.read(key) if await self._storage.exists(key) else b""
        new = "".join(f"{entry.model_dump_json()}\n" for entry in usage)
        await self._storage.write(key, old + new.encode())

    def check(self, name: str) -> str:
        if not RUN_NAME.fullmatch(name):
            raise RunNameError(name)
        return name
