from manim import (
    DOWN,
    UP,
    DashedVMobject,
    Mobject,
    RoundedRectangle,
    Square,
    SurroundingRectangle,
    Text,
    UpdateFromFunc,
    VGroup,
    tempconfig,
)

from animation.kit import theme

UNWRAPPED_PX = 20_000


class Card(RoundedRectangle):
    """A panel that holds content. The layout check keeps text from crossing its edge."""

    def __init__(
        self, width: float, height: float, color: str = theme.LINE, fill: str = theme.CARD
    ) -> None:
        super().__init__(
            width=width,
            height=height,
            corner_radius=0.16,
            color=color,
            stroke_width=3,
            fill_color=fill,
            fill_opacity=1,
        )


def text(value: str, size: float = 34, color: str = theme.INK, font: str = theme.HAND) -> Text:
    """A line of text. Rendered large and scaled down, because Pango kerns badly when small."""
    # Manim wraps text at the pixel width of the output, so drafts and finals would differ.
    with tempconfig({"pixel_width": UNWRAPPED_PX}):
        line = Text(value, font=font, font_size=96, color=color)
    return line.scale(size / 96)


def title(*lines: str, size: float = 50) -> VGroup:
    """The section title at the top; lines alternate between white and yellow."""
    colors = (theme.INK, theme.YELLOW)
    rows = [text(line, size, colors[i % 2]) for i, line in enumerate(lines)]
    return VGroup(*rows).arrange(DOWN, buff=0.2).move_to(UP * theme.TITLE_Y)


def pill(
    value: str, fill: str, size: float = 32, ink: str = theme.BACKGROUND, font: str = theme.HAND
) -> VGroup:
    """A filled label."""
    label = text(value, size, ink, font)
    box = RoundedRectangle(
        width=label.width + 0.4,
        height=label.height + 0.28,
        corner_radius=0.16,
        stroke_width=0,
        fill_color=fill,
        fill_opacity=1,
    )
    return VGroup(box, label)


def chip(
    value: str,
    color: str | None = None,
    size: float = 30,
    width: float | None = None,
    font: str = theme.HAND,
) -> VGroup:
    """A small card with one token or word: ``[0]`` is the card, ``[1]`` the text."""
    label = text(value, size, theme.INK, font)
    box = Card(width or label.width + 0.34, 0.6, color or theme.DIM, theme.SOFT)
    if color:
        box.set_fill(color, opacity=0.25)
    return VGroup(box, label)


def model(name: str, color: str, width: float, height: float) -> VGroup:
    """A model card: ``[0]`` card, ``[1]`` dots standing for the weights, ``[2]`` name."""
    box = Card(width, height, color)
    cols, rows = int(width / 0.3), max(1, int((height - 0.7) / 0.26))
    dots = VGroup(
        *[
            Square(0.1, stroke_width=0, fill_color=color, fill_opacity=0.55)
            for _ in range(cols * rows)
        ]
    )
    dots.arrange_in_grid(rows=rows, cols=cols, buff=0.16).move_to(box.get_center() + DOWN * 0.22)
    label = text(name, 30, color).move_to(box.get_top() + DOWN * 0.34)
    return VGroup(box, dots, label)


def marching(mob: Mobject, color: str = theme.INK, buff: float = 0.1) -> DashedVMobject:
    """A dashed frame around ``mob``."""
    frame = SurroundingRectangle(mob, color=color, buff=buff, corner_radius=0.14, stroke_width=3)
    return DashedVMobject(frame, num_dashes=36)


def swap(old: Mobject, new: Mobject) -> UpdateFromFunc:
    """Animation that replaces a counter at once: ``self.play(swap(old, new))``."""
    return UpdateFromFunc(old, lambda m: m.become(new))
