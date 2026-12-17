from dataclasses import dataclass
from typing import ClassVar

from animation.exceptions import AppError


@dataclass(eq=False)
class PipelineError(AppError):
    """Base class of the pipeline errors."""


@dataclass(eq=False)
class SourceInvalidError(PipelineError):
    TEMPLATE: ClassVar[str] = "invalid source {path}: {reason}"

    path: str
    reason: str


@dataclass(eq=False)
class SceneMissingError(PipelineError):
    TEMPLATE: ClassVar[str] = "missing source file: {path}"

    path: str


@dataclass(eq=False)
class RunNameError(PipelineError):
    TEMPLATE: ClassVar[str] = "invalid run name: {name!r}"

    name: str


@dataclass(eq=False)
class ScriptExistsError(PipelineError):
    TEMPLATE: ClassVar[str] = "run '{name}' already has a script; set replace=True to replace it"

    name: str


@dataclass(eq=False)
class ConfigMissingError(PipelineError):
    TEMPLATE: ClassVar[str] = "set {names} in the environment or .env"

    names: str


@dataclass(eq=False)
class BuildFailedError(PipelineError):
    TEMPLATE: ClassVar[str] = "no version of these scenes rendered: {scenes}"

    scenes: list[str]
