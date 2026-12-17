from dataclasses import dataclass, field
from pathlib import Path

from animation.agents.illustration.exceptions import UnknownDrawingError
from animation.agents.illustration.models import Svg
from animation.agents.script.models import ArtSpec
from animation.browser.chrome import Chrome


@dataclass
class DrawingContext:
    art: ArtSpec
    directory: Path
    chrome: Chrome
    drawing: Svg | None = None
    checked: dict[str, Svg] = field(default_factory=dict)  # passed the check, by file name
    written: int = 0

    @property
    def saved(self) -> bool:
        return self.drawing is not None

    @property
    def fallback(self) -> Svg | None:
        """The last drawing that passed the check, for a run that ends before it saves."""
        return next(reversed(self.checked.values()), None)

    def new_name(self) -> str:
        self.written += 1
        return f"drawing_{self.written}.svg"

    def require(self, name: str) -> None:
        # Only names that new_name() gave out: the model must not reach other files.
        if name not in {f"drawing_{i}.svg" for i in range(1, self.written + 1)}:
            raise UnknownDrawingError(name)

    def pass_check(self, name: str, drawing: Svg) -> None:
        self.checked[name] = drawing

    def save(self, name: str) -> list[str]:
        self.require(name)
        if name not in self.checked:
            return [f"{name} has not passed check_drawing"]
        self.drawing = self.checked[name]
        return []
