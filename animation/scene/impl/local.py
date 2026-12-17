import asyncio
import io
import os
import shutil
import signal
import sys
import tempfile
from contextlib import suppress
from pathlib import Path

import av
import structlog

from animation.scene.contract import Area, Frame, Manifest, RenderInput
from animation.scene.exceptions import (
    OutputMissingError,
    RenderFailedError,
    RenderTimeoutError,
    SandboxUnavailableError,
    UnsafePathError,
)
from animation.scene.interface import Rendering, SceneEngine, SceneSource
from animation.templating.services import TextTemplates

logger = structlog.get_logger()

SANDBOX_EXEC = Path("/usr/bin/sandbox-exec")
BOOT = (
    "import sys; sys.path.insert(0, sys.argv[1]); "
    "from animation.kit.runner import main; main(sys.argv[2])"
)
LOG_TAIL_CHARS = 1500


class LocalSceneEngine(SceneEngine):
    """Manim in a macOS sandbox, in a throwaway folder that is all the scene code can see."""

    def __init__(
        self,
        templates: TextTemplates,
        package_dir: Path,
        python: Path,
        timeout_s: float,
        *,
        concurrency: int,
    ) -> None:
        self._templates = templates
        self._package_dir = package_dir
        self._python = python
        self._timeout_s = timeout_s
        self._gate = asyncio.Semaphore(concurrency)

    async def render(self, source: SceneSource, frame: Frame, safe_area: Area) -> Rendering:
        with tempfile.TemporaryDirectory(prefix="animation-") as folder:
            root = await asyncio.to_thread(self._prepare, Path(folder), source, frame, safe_area)
            async with self._gate:
                await self._run(root)
            return await asyncio.to_thread(self._collect, root / "work")

    def _prepare(self, folder: Path, source: SceneSource, frame: Frame, safe_area: Area) -> Path:
        if not SANDBOX_EXEC.exists():
            raise SandboxUnavailableError(SANDBOX_EXEC)
        root = folder.resolve()
        work = root / "work"
        for name in ("art", "audio", "out", "tmp"):
            (work / name).mkdir(parents=True)
        library = work / "lib" / "animation"
        ignore = shutil.ignore_patterns("__pycache__")
        shutil.copytree(self._package_dir / "kit", library / "kit", ignore=ignore)
        (library / "scene").mkdir()
        for name in ("__init__.py", "scene/__init__.py", "scene/contract.py"):
            shutil.copyfile(self._package_dir / name, library / name)

        (work / "scene.py").write_text(source.code, encoding="utf-8")
        art = {name: work / "art" / f"{name}.svg" for name in source.art}
        for name, path in art.items():
            path.write_text(source.art[name], encoding="utf-8")
        beats = dict(source.beats)
        for beat_id, data in source.audio.items():
            path = work / "audio" / f"{beat_id}.wav"
            path.write_bytes(data)
            beats[beat_id] = beats[beat_id].model_copy(update={"audio": path})
        job = RenderInput(
            beats=beats,
            art_paths=art,
            scene_path=work / "scene.py",
            out_dir=work / "out",
            frame=frame,
            safe_area=safe_area,
        )
        (work / "input.json").write_text(job.model_dump_json(), encoding="utf-8")
        (root / "sandbox.sb").write_text(self._profile(work), encoding="utf-8")
        return root

    def _profile(self, work: Path) -> str:
        temporary = Path("/private/var/folders")
        denied = [Path.home(), Path("/private/tmp"), temporary, Path("/Volumes"), Path.cwd()]
        readable = [
            work,
            Path(sys.prefix),
            Path(sys.base_prefix),
            Path.home() / "Library" / "Fonts",
        ]
        for path in (*denied, *readable):
            if '"' in str(path) or "\\" in str(path):
                raise UnsafePathError(path)
        return self._templates.render(
            "sandbox.sb.j2",
            denied=[p.resolve() for p in denied],
            readable=[p.resolve() for p in readable],
            executable=[Path(p).resolve() for p in (sys.prefix, sys.base_prefix)],
            work=work,
        )

    async def _run(self, root: Path) -> None:
        work = root / "work"
        env = {
            "PATH": "/usr/bin:/bin",
            "HOME": str(work),
            "TMPDIR": str(work / "tmp"),
            "LANG": "en_US.UTF-8",
        }
        command = [str(SANDBOX_EXEC), "-f", str(root / "sandbox.sb"), str(self._python)]
        command += ["-I", "-B", "-c", BOOT, str(work / "lib"), str(work / "input.json")]
        logger.info("render_started")
        with (root / "render.log").open("wb") as output:
            process = await asyncio.create_subprocess_exec(
                *command, cwd=work, env=env, stdout=output, stderr=output, start_new_session=True
            )
            try:
                code = await asyncio.wait_for(process.wait(), self._timeout_s)
            except TimeoutError as error:
                raise RenderTimeoutError(self._timeout_s) from error
            finally:
                # The whole group: scene code may have left children behind.
                with suppress(ProcessLookupError, PermissionError):
                    os.killpg(process.pid, signal.SIGKILL)
                await process.wait()
        if code != 0:
            log = (root / "render.log").read_text(encoding="utf-8", errors="replace")
            raise RenderFailedError(code, log[-LOG_TAIL_CHARS:])

    def _collect(self, work: Path) -> Rendering:
        manifest_path, video_path = work / "out" / "manifest.json", work / "out" / "video.mp4"
        # The sandboxed code owns this folder: a link could point at a file it cannot read itself.
        for path in (manifest_path, video_path):
            if path.resolve() != path or not path.is_file():
                raise OutputMissingError(path.name)
        manifest = Manifest.model_validate_json(manifest_path.read_bytes())
        return Rendering(
            video=video_path.read_bytes(),
            manifest=manifest,
            frames=self._frames(video_path, manifest),
        )

    def _frames(self, video: Path, manifest: Manifest) -> dict[str, bytes]:
        with av.open(str(video)) as container:
            stream = container.streams.video[0]
            fps = float(stream.average_rate or 1)
            wanted = {
                max(0, int((beat.start + beat.actual) * fps) - 2): beat.id
                for beat in manifest.beats
            }
            frames = {}
            for index, picture in enumerate(container.decode(stream)):
                if index in wanted:
                    buffer = io.BytesIO()
                    picture.to_image().save(buffer, format="PNG")
                    frames[wanted[index]] = buffer.getvalue()
        return frames
