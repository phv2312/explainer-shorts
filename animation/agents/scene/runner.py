import structlog
from agents import Agent

from animation.agents.exceptions import CallLimitError, ModelRunFailedError
from animation.agents.illustration.models import Svg
from animation.agents.runner import ModelRuns
from animation.agents.scene.context import Attempt, SceneContext
from animation.agents.scene.prompts import ScenePrompts
from animation.agents.script.models import SceneSpec
from animation.scene.contract import Area, Frame
from animation.scene.interface import SceneEngine, SceneSource

MAX_TURNS = 10  # renders, looks at frames and the save for one scene

logger = structlog.get_logger()


class SceneWriter:
    def __init__(
        self,
        agent: Agent[SceneContext],
        runs: ModelRuns,
        engine: SceneEngine,
        prompts: ScenePrompts,
        frame: Frame,
        safe_area: Area,
    ) -> None:
        self._agent = agent
        self._runs = runs
        self._engine = engine
        self._prompts = prompts
        self._frame = frame
        self._safe_area = safe_area

    async def write(
        self, topic: str, method: str, scene: SceneSpec, source: SceneSource, art: Svg | None
    ) -> Attempt | None:
        """The saved version of the scene, else the best one, or ``None`` when none rendered."""
        context = SceneContext(
            topic=topic,
            method=method,
            scene=scene,
            source=source,
            art=art,
            engine=self._engine,
            frame=self._frame,
            safe_area=self._safe_area,
        )
        try:
            await self._runs.run(
                self._agent,
                self._prompts.request,
                context=context,
                stage=method,
                max_turns=MAX_TURNS,
            )
        except (CallLimitError, ModelRunFailedError) as error:
            # A version that already rendered is still good.
            logger.warning("scene_run_stopped", scene=method, reason=str(error))
        result = context.result
        if result and result.problems:
            logger.warning("scene_has_problems", scene=method, problems=len(result.problems))
        return result
