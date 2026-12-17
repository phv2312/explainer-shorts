from collections.abc import Iterator
from itertools import combinations
from pathlib import Path
from typing import ClassVar, Literal

from pydantic import BaseModel


class Frame(BaseModel):
    width_px: int
    height_px: int
    fps: int
    width: float
    height: float


class Box(BaseModel):
    left: float
    right: float
    bottom: float
    top: float

    @property
    def area(self) -> float:
        return max(0.0, self.right - self.left) * max(0.0, self.top - self.bottom)

    def shared_area(self, other: "Box") -> float:
        width = min(self.right, other.right) - max(self.left, other.left)
        height = min(self.top, other.top) - max(self.bottom, other.bottom)
        return max(0.0, width) * max(0.0, height)

    def contains(self, other: "Box", margin: float) -> bool:
        return (
            other.left >= self.left - margin
            and other.right <= self.right + margin
            and other.bottom >= self.bottom - margin
            and other.top <= self.top + margin
        )


class Area(Box):
    """The part of the frame that content must stay in."""


class Element(BaseModel):
    kind: Literal["text", "card"]
    label: str
    box: Box
    contrast: float = 21.0  # WCAG ratio of a text against what lies under it


class Snapshot(BaseModel):
    start: float
    end: float
    changed: bool
    visible: int
    extent: Box | None
    elements: list[Element]


class BeatInput(BaseModel):
    scene: str
    say: str
    seconds: float
    audio: Path | None = None  # relative to the source folder in beats.json


class RenderInput(BaseModel):
    beats: dict[str, BeatInput]
    art_paths: dict[str, Path]
    scene_path: Path
    out_dir: Path
    frame: Frame
    safe_area: Area


class Problem(BaseModel):
    scene: str
    beat: str
    message: str


class BeatRecord(BaseModel):
    id: str
    scene: str
    say: str
    start: float
    planned: float
    actual: float
    snapshots: list[Snapshot]


class Manifest(BaseModel):
    MAX_STILL_S: ClassVar[float] = 5.0
    MAX_BLANK_S: ClassVar[float] = 1.5
    MAX_OVERRUN_S: ClassVar[float] = 0.35
    MAX_TEXT_OVERLAP: ClassVar[float] = 0.12
    MARGIN: ClassVar[float] = 0.06
    MIN_CONTRAST: ClassVar[float] = 2.5

    beats: list[BeatRecord]
    safe_area: Area

    def with_safe_area(self, area: Area) -> "Manifest":
        """The scene code wrote the manifest; judge it against our safe area, not its own."""
        return self.model_copy(update={"safe_area": area})

    def problems(self) -> list[Problem]:
        found: dict[tuple[str, str], Problem] = {}
        for beat, message in self._findings():
            problem = Problem(scene=beat.scene, beat=beat.id, message=message)
            found.setdefault((beat.id, message), problem)
        return list(found.values())

    def srt(self) -> str:
        blocks = []
        for index, beat in enumerate(self.beats, start=1):
            end = beat.start + beat.actual
            blocks.append(f"{index}\n{_stamp(beat.start)} --> {_stamp(end)}\n{beat.say}\n")
        return "\n".join(blocks)

    def _findings(self) -> Iterator[tuple[BeatRecord, str]]:
        still = 0.0
        blank = 0.0
        visible = 0
        for beat in self.beats:
            if beat.actual > beat.planned + self.MAX_OVERRUN_S:
                over = beat.actual - beat.planned
                yield beat, f"animations run {over:.1f}s longer than the narration"
            for shot in beat.snapshots:
                length = shot.end - shot.start
                still = 0.0 if shot.changed else still + length
                # Report once, in the beat where the limit is crossed.
                if still > self.MAX_STILL_S >= still - length:
                    yield beat, f"nothing changes on screen for more than {self.MAX_STILL_S:.0f}s"
                blank = blank + length if visible == shot.visible == 0 else 0.0
                if blank > self.MAX_BLANK_S >= blank - length:
                    yield beat, f"blank screen for more than {self.MAX_BLANK_S}s"
                visible = shot.visible
                for message in self._layout_findings(shot):
                    yield beat, message

    def _layout_findings(self, shot: Snapshot) -> Iterator[str]:
        if shot.extent and not self.safe_area.contains(shot.extent, self.MARGIN):
            yield "content leaves the safe area"
        texts = [e for e in shot.elements if e.kind == "text"]
        cards = [e for e in shot.elements if e.kind == "card"]
        for text in texts:
            if text.contrast < self.MIN_CONTRAST:
                yield f"text '{text.label}' is too faint to read on its background"
        for first, second in combinations(texts, 2):
            smaller = min(first.box.area, second.box.area)
            shared = first.box.shared_area(second.box)
            if first.label != second.label and shared > self.MAX_TEXT_OVERLAP * smaller:
                yield f"text '{first.label}' overlaps text '{second.label}'"
        for text in texts:
            for card in cards:
                crossing = card.box.shared_area(text.box) > self.MAX_TEXT_OVERLAP * text.box.area
                if crossing and not card.box.contains(text.box, self.MARGIN):
                    yield f"text '{text.label}' crosses the edge of a card"


def _stamp(seconds: float) -> str:
    millis = round(seconds * 1000)
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"
