from dataclasses import dataclass
from typing import ClassVar

from animation.agents.exceptions import AgentsError


@dataclass(eq=False)
class IllustrationError(AgentsError):
    """Base class of the drawing errors."""


@dataclass(eq=False)
class UnknownDrawingError(IllustrationError):
    TEMPLATE: ClassVar[str] = "no drawing at '{path}'; use a path that write_drawing returned"

    path: str
