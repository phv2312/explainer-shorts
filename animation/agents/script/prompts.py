from pathlib import Path

from agents import Agent, RunContextWrapper

from animation.agents.script.context import ScriptContext
from animation.agents.script.models import ArtSpec, Beat, Script
from animation.templating.services import TextTemplates

TEMPLATE_DIR = Path(__file__).parent / "templates"


class ScriptPrompts:
    """The prompt of the script agent and the readable view of its script."""

    def __init__(self, templates: TextTemplates | None = None) -> None:
        self._templates = templates or TextTemplates(TEMPLATE_DIR)

    def write_for(self, ctx: RunContextWrapper[ScriptContext], _: Agent[ScriptContext]) -> str:
        return self._templates.render(
            "write.txt.j2", topic=ctx.context.topic, script=Script, beat=Beat, art=ArtSpec
        )

    def markdown(self, script: Script) -> str:
        return self._templates.render("script.md.j2", script=script) + "\n"
