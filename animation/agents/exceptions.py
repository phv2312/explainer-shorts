from dataclasses import dataclass
from typing import ClassVar

from animation.exceptions import AppError


@dataclass(eq=False)
class AgentsError(AppError):
    """Base class of the agent layer errors."""


@dataclass(eq=False)
class CallLimitError(AgentsError):
    TEMPLATE: ClassVar[str] = "reached the limit of {limit} model calls"

    limit: int


@dataclass(eq=False)
class ModelRunFailedError(AgentsError):
    TEMPLATE: ClassVar[str] = "model run '{stage}' failed: {reason}"

    stage: str
    reason: str


@dataclass(eq=False)
class NoScriptSavedError(AgentsError):
    TEMPLATE: ClassVar[str] = "the model saved no script"
