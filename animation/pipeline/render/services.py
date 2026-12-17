from animation.pipeline.render.models import RenderResult
from animation.pipeline.repositories import RunRepository
from animation.scene.contract import Area, Frame
from animation.scene.interface import SceneEngine, SceneSource


class RenderPipeline:
    def __init__(self, runs: RunRepository, engine: SceneEngine, safe_area: Area) -> None:
        self._runs = runs
        self._engine = engine
        self._safe_area = safe_area

    async def render(self, name: str, source: SceneSource, frame: Frame) -> RenderResult:
        self._runs.check(name)  # before the render, which can take minutes
        rendering = await self._engine.render(source, frame, self._safe_area)
        manifest = rendering.manifest.with_safe_area(self._safe_area)
        await self._runs.publish(name, rendering, manifest)
        seconds = sum(beat.actual for beat in manifest.beats)
        return RenderResult(seconds=seconds, problems=manifest.problems())
