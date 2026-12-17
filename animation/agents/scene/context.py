from collections.abc import Mapping
from dataclasses import dataclass, field

from animation.agents.illustration.models import Svg
from animation.agents.script.models import SceneSpec
from animation.scene.contract import Area, Frame
from animation.scene.interface import SceneEngine, SceneSource


@dataclass(frozen=True)
class Attempt:
    code: str
    problems: list[str]


@dataclass
class SceneContext:
    """One scene. ``source`` holds only its beats, art and audio; the code is what gets written."""

    topic: str
    method: str
    scene: SceneSpec
    source: SceneSource
    art: Svg | None
    engine: SceneEngine
    frame: Frame
    safe_area: Area
    best: Attempt | None = None  # fewest measured problems, the latest of those
    rendered: Attempt | None = None  # the latest successful render
    frames: Mapping[str, bytes] = field(default_factory=dict)  # of that render
    viewed: bool = False  # the model has looked at those frames
    chosen: Attempt | None = None

    @property
    def saved(self) -> bool:
        return self.chosen is not None

    @property
    def result(self) -> Attempt | None:
        """What the model saved, else the best render of a run that ended before it saved."""
        return self.chosen or self.best

    def forget_render(self) -> None:
        self.rendered, self.frames, self.viewed = None, {}, False

    def keep(self, attempt: Attempt, frames: Mapping[str, bytes]) -> None:
        self.rendered, self.frames, self.viewed = attempt, frames, False
        if self.best is None or len(attempt.problems) <= len(self.best.problems):
            self.best = attempt

    def view(self) -> Mapping[str, bytes]:
        self.viewed = self.rendered is not None
        return self.frames

    def save(self) -> list[str]:
        if self.rendered is None or self.best is None:
            return ["nothing to save: call render_scene until it renders"]
        if not self.viewed:
            return ["call view_frames and look at this render before you save it"]
        if len(self.rendered.problems) > len(self.best.problems):
            return [
                f"an earlier render had {len(self.best.problems)} problems and this one has "
                f"{len(self.rendered.problems)}; fix them first",
                *self.rendered.problems,
            ]
        self.chosen = self.rendered
        return []
