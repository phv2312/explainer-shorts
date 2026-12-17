import inspect
from collections.abc import Callable, Sequence
from pathlib import Path

from agents import Agent, RunContextWrapper

from animation.agents.scene.context import SceneContext
from animation.kit import Short, chip, marching, model, pill, swap, text, theme, title
from animation.kit.shapes import Card
from animation.scene.contract import Manifest
from animation.templating.services import TextTemplates

TEMPLATE_DIR = Path(__file__).parent / "templates"


class ScenePrompts:
    """The prompt of the scene agent and the module its code is put in."""

    request = "Build the scene."

    def __init__(self, templates: TextTemplates | None = None) -> None:
        self._templates = templates or TextTemplates(TEMPLATE_DIR)

    def write_for(self, ctx: RunContextWrapper[SceneContext], _: Agent[SceneContext]) -> str:
        context = ctx.context
        art = context.scene.art if context.art else None
        return self._templates.render(
            "write.txt.j2",
            topic=context.topic,
            method=context.method,
            scene=context.scene,
            seconds={k: beat.seconds for k, beat in context.source.beats.items()},
            art=context.art.svg if context.art else "",
            art_parts=art.ids if art else [],
            art_name=art.name if art else "",
            art_height=art.height if art else 0,
            api=self._kit_reference(),
            frame=context.frame,
            area=context.safe_area,
            slow=Short.slow,
            limits=Manifest,
        )

    def module(self, codes: Sequence[str]) -> str:
        return self._templates.render("module.py.j2", codes=codes) + "\n"

    def _kit_reference(self) -> str:
        entries: list[tuple[str, Callable[..., object]]] = [
            (f.__name__, f) for f in (text, title, pill, chip, model, marching, swap, Card)
        ]
        entries += [
            ("self.say", Short.say),
            ("self.stack", Short.stack),
            ("self.clear_all", Short.clear_all),
        ]
        lines = []
        for name, item in entries:
            full = inspect.signature(item).replace(return_annotation=inspect.Signature.empty)
            signature = str(full).replace("self, ", "")
            doc = " ".join((inspect.getdoc(item) or "").split())
            lines.append(f"- {name}{signature}: {doc}")
        colors = [name for name, value in vars(theme).items() if str(value).startswith("#")]
        surfaces = ["BACKGROUND", "CARD", "SOFT", "LINE"]
        bright = [name for name in colors if name not in surfaces]
        lines.append(
            f"- Colors for text and highlighted strokes: {', '.join(bright)} (DIM is muted)."
        )
        lines.append(f"- Background and border colors, NOT for text: {', '.join(surfaces)}.")
        lines.append("- On a bright fill (pill, colored cell) text must be BACKGROUND.")
        lines.append("- Fonts: HAND (default), MONO for numbers and code.")
        return "\n".join(lines)
