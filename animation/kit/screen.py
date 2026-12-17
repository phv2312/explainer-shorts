from collections.abc import Iterator, Sequence

import numpy as np
from manim import ManimColor, Mobject, Text, VMobject

from animation.kit import theme
from animation.kit.shapes import Card
from animation.scene.contract import Box, Element


class Screen:
    """The visible mobjects of one moment."""

    def __init__(self, mobjects: Sequence[Mobject]) -> None:
        self._items = list(self._walk(mobjects, set()))
        drawn = [
            (leaf, item if isinstance(item, Text) else None)
            for item in self._items
            for leaf in (item.family_members_with_points() if isinstance(item, Text) else [item])
            if self._shows(leaf)
        ]
        drawn.sort(key=lambda pair: pair[0].z_index)  # stable, like the camera
        self._leaves = [leaf for leaf, _ in drawn]
        self._owners = [owner for _, owner in drawn]

    @property
    def visible(self) -> int:
        """How many shapes can be seen."""
        return len(self._leaves)

    def signature(self) -> list[tuple[object, ...]]:
        """Changes when anything visible moves, appears, disappears or changes color."""
        return [
            (
                *(round(float(v), 2) for v in (*leaf.get_left()[:2], *leaf.get_top()[:2])),
                leaf.get_fill_color().to_hex(),
                round(float(leaf.get_fill_opacity()), 2),
                round(float(leaf.get_stroke_opacity()), 2),
            )
            for leaf in self._leaves
            if isinstance(leaf, VMobject)
        ]

    def extent(self) -> Box | None:
        """The box around everything visible."""
        boxes = [self._box(leaf) for leaf in self._leaves]
        if not boxes:
            return None
        return Box(
            left=min(b.left for b in boxes),
            right=max(b.right for b in boxes),
            bottom=min(b.bottom for b in boxes),
            top=max(b.top for b in boxes),
        )

    def elements(self) -> list[Element]:
        """The visible texts and cards."""
        found = []
        for item in self._items:
            if isinstance(item, Text) and any(map(self._shows, item.family_members_with_points())):
                found.append(
                    Element(
                        kind="text",
                        label=item.original_text,
                        box=self._box(item),
                        contrast=self._contrast(item),
                    )
                )
            elif isinstance(item, Card) and self._shows(item):
                found.append(Element(kind="card", label="card", box=self._box(item)))
        return found

    def _contrast(self, item: Text) -> float:
        """Contrast of a text against the fills painted under its center."""
        x, y = item.get_center()[:2]
        under = np.array(ManimColor(theme.BACKGROUND).to_rgb())
        for leaf, owner in zip(self._leaves, self._owners, strict=True):
            if owner is item:
                ink = self._paint(under, leaf)
                light, dark = sorted((self._luminance(ink), self._luminance(under)), reverse=True)
                return (light + 0.05) / (dark + 0.05)
            box = self._box(leaf)
            if owner is None and box.left <= x <= box.right and box.bottom <= y <= box.top:
                under = self._paint(under, leaf)
        return 21.0

    def _paint(self, under: np.ndarray, leaf: Mobject) -> np.ndarray:
        if not isinstance(leaf, VMobject):
            return under
        alpha = float(leaf.get_fill_opacity())
        return under * (1 - alpha) + np.array(leaf.get_fill_color().to_rgb()) * alpha

    def _luminance(self, rgb: np.ndarray) -> float:
        linear = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
        return float(linear @ (0.2126, 0.7152, 0.0722))

    def _walk(self, mobjects: Sequence[Mobject], seen: set[int]) -> Iterator[Mobject]:
        for mob in mobjects:
            if id(mob) in seen:
                continue
            seen.add(id(mob))
            yield mob
            if not isinstance(mob, Text):
                yield from self._walk(mob.submobjects, seen)

    def _shows(self, mob: Mobject) -> bool:
        if not isinstance(mob, VMobject) or not mob.has_points():
            return False
        stroked = mob.get_stroke_width() > 0 and mob.get_stroke_opacity() > 0.05
        return bool(mob.get_fill_opacity() > 0.05 or stroked)

    def _box(self, mob: Mobject) -> Box:
        return Box(
            left=float(mob.get_left()[0]),
            right=float(mob.get_right()[0]),
            bottom=float(mob.get_bottom()[1]),
            top=float(mob.get_top()[1]),
        )
