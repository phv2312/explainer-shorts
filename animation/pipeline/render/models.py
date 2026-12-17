from dataclasses import dataclass, field

from animation.scene.contract import Problem


@dataclass(frozen=True)
class RenderResult:
    seconds: float
    problems: list[Problem]
    missing_art: list[str] = field(default_factory=list)
