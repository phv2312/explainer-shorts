from collections.abc import Sequence
from pathlib import Path

from agents import Agent, RunContextWrapper

from animation.agents.illustration.context import DrawingContext
from animation.agents.illustration.models import ALLOWED, MAX_DRAWINGS
from animation.templating.services import TextTemplates

TEMPLATE_DIR = Path(__file__).parent / "templates"


class IllustrationPrompts:
    """The prompts of the drawing agent and the page that checks its drawing."""

    request = "Draw the diagram."

    def __init__(self, templates: TextTemplates | None = None) -> None:
        self._templates = templates or TextTemplates(TEMPLATE_DIR)

    def draw_for(self, ctx: RunContextWrapper[DrawingContext], _: Agent[DrawingContext]) -> str:
        return self._templates.render(
            "draw.txt.j2", art=ctx.context.art, tags=ALLOWED, drawings=MAX_DRAWINGS
        )

    def page(
        self, svg: str, *, width: int, height: int, required: Sequence[str], nonce: str
    ) -> str:
        return self._templates.render(
            "page.html.j2",
            svg=svg,
            width=width,
            height=height,
            required=list(required),
            nonce=nonce,
        )
