import asyncio
from dataclasses import replace

import structlog

from animation.agents.illustration.models import Svg
from animation.agents.illustration.runner import Illustrator
from animation.agents.runner import ModelRuns
from animation.agents.scene.prompts import ScenePrompts
from animation.agents.scene.runner import SceneWriter
from animation.agents.script.models import ArtSpec, SceneSpec, Script
from animation.exceptions import AppError
from animation.pipeline.build.models import BuildRequest
from animation.pipeline.exceptions import BuildFailedError, SourceInvalidError
from animation.pipeline.render.models import RenderResult
from animation.pipeline.render.services import RenderPipeline
from animation.pipeline.repositories import RunRepository
from animation.scene.contract import BeatInput
from animation.scene.interface import SceneSource
from animation.voice.interface import Voice

logger = structlog.get_logger()


class BuildPipeline:
    GAP_S = 0.5  # silence after each spoken line

    def __init__(
        self,
        runs: RunRepository,
        illustrator: Illustrator,
        scene_writer: SceneWriter,
        scene_prompts: ScenePrompts,
        renderer: RenderPipeline,
        model_runs: ModelRuns,
        voice: Voice | None,
    ) -> None:
        self._voice = voice
        self._runs = runs
        self._illustrator = illustrator
        self._scene_writer = scene_writer
        self._scene_prompts = scene_prompts
        self._renderer = renderer
        self._model_runs = model_runs

    async def build(self, request: BuildRequest) -> RenderResult:
        script = await self._runs.load_script(request.name)
        if problems := script.source_problems():
            raise SourceInvalidError(f"{request.name}/script.yaml", "; ".join(problems))
        try:
            return await self._build(script, request)
        finally:
            await self._runs.append_usage(request.name, self._model_runs.usage)

    async def _build(self, script: Script, request: BuildRequest) -> RenderResult:
        # Method names get a prefix so a scene called "stack" cannot shadow the kit.
        scenes = {f"scene_{scene.id}": scene for scene in script.scenes}
        beats, audio = await self._beats(scenes)
        drawings = await self._draw(request.name, scenes)
        sources = {}
        for method, scene in scenes.items():
            ids = [beat.id for beat in scene.beats]
            drawing = drawings.get(method)
            sources[method] = SceneSource(
                code="",
                beats={i: beats[i] for i in ids},
                art={scene.art.name: drawing.svg} if scene.art and drawing else {},
                audio={i: audio[i] for i in ids if i in audio},
            )
        try:
            async with asyncio.TaskGroup() as group:
                tasks = [
                    group.create_task(
                        self._scene_writer.write(
                            script.topic, method, scene, sources[method], drawings.get(method)
                        )
                    )
                    for method, scene in scenes.items()
                ]
        except* AppError as errors:
            raise errors.exceptions[0] from None
        attempts = [task.result() for task in tasks]
        source = SceneSource(
            code=self._scene_prompts.module([a.code for a in attempts if a]),
            beats=beats,
            art={name: svg for s in sources.values() for name, svg in s.art.items()},
            audio=audio,
        )
        # Saved before any failure: the drawings, voice and code are already paid for.
        await self._runs.source(request.name).save(source)
        failed = [method for method, a in zip(scenes, attempts, strict=True) if a is None]
        if failed:
            raise BuildFailedError(failed)
        result = await self._renderer.render(request.name, source, request.draft)
        if request.final:
            result = await self._renderer.render(request.name, source, request.final)
        missing = [scene.art.name for m, scene in scenes.items() if scene.art and m not in drawings]
        return replace(result, missing_art=missing)

    async def _beats(
        self, scenes: dict[str, SceneSpec]
    ) -> tuple[dict[str, BeatInput], dict[str, bytes]]:
        beats, audio = {}, {}
        for method, scene in scenes.items():
            for beat in scene.beats:
                seconds = beat.seconds
                if self._voice:
                    speech = await self._voice.speak(beat.say)
                    seconds = round(speech.seconds + self.GAP_S, 2)
                    audio[beat.id] = speech.audio
                beats[beat.id] = BeatInput(scene=method, say=beat.say, seconds=seconds)
        return beats, audio

    async def _draw(self, name: str, scenes: dict[str, SceneSpec]) -> dict[str, Svg]:
        specs = {method: scene.art for method, scene in scenes.items() if scene.art}
        try:
            async with asyncio.TaskGroup() as group:
                tasks = {m: group.create_task(self._drawing(name, a)) for m, a in specs.items()}
        except* AppError as errors:
            raise errors.exceptions[0] from None
        drawings = {method: svg for method, task in tasks.items() if (svg := task.result())}
        for method in specs.keys() - drawings.keys():
            logger.warning("drawing_missing", scene=method, art=specs[method].name)
        return drawings

    async def _drawing(self, name: str, art: ArtSpec) -> Svg | None:
        """The drawing kept from an earlier build, else a new one, kept as soon as it is done."""
        if kept := await self._runs.load_drawing(name, art):
            return kept
        drawing = await self._illustrator.draw(art)
        if drawing:
            await self._runs.save_drawing(name, art, drawing)
        return drawing
