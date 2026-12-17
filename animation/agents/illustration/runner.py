import tempfile
from pathlib import Path

import structlog
from agents import Agent

from animation.agents.exceptions import CallLimitError, ModelRunFailedError
from animation.agents.illustration.context import DrawingContext
from animation.agents.illustration.models import MAX_DRAWINGS, Svg
from animation.agents.illustration.prompts import IllustrationPrompts
from animation.agents.runner import ModelRuns
from animation.agents.script.models import ArtSpec
from animation.browser.chrome import Chrome

MAX_TURNS = 3 * MAX_DRAWINGS  # each drawing: write, check and save

logger = structlog.get_logger()


class Illustrator:
    def __init__(
        self,
        agent: Agent[DrawingContext],
        runs: ModelRuns,
        chrome: Chrome,
        prompts: IllustrationPrompts,
    ) -> None:
        self._agent = agent
        self._runs = runs
        self._chrome = chrome
        self._prompts = prompts

    async def draw(self, art: ArtSpec) -> Svg | None:
        """The drawing of ``art``, or ``None`` when no try passed the check."""
        self._chrome.require()  # fail the build before paying for a drawing nobody can check
        with tempfile.TemporaryDirectory() as folder:
            context = DrawingContext(art, Path(folder), self._chrome)
            try:
                await self._runs.run(
                    self._agent,
                    self._prompts.request,
                    context=context,
                    stage=f"art:{art.name}",
                    max_turns=MAX_TURNS,
                )
            except (CallLimitError, ModelRunFailedError) as error:
                # The scene is built without a drawing, or with one that already passed.
                logger.warning("drawing_run_stopped", art=art.name, reason=str(error))
            return context.drawing or context.fallback
