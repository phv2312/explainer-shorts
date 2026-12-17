from dataclasses import dataclass
from pathlib import Path
from typing import ClassVar

from animation.exceptions import AppError


@dataclass(eq=False)
class SceneError(AppError):
    """Base class of the scene render errors."""


@dataclass(eq=False)
class SandboxUnavailableError(SceneError):
    TEMPLATE: ClassVar[str] = "{path} is missing; rendering needs the macOS sandbox"

    path: Path


@dataclass(eq=False)
class UnsafePathError(SceneError):
    TEMPLATE: ClassVar[str] = "path cannot be used in a sandbox profile: {path}"

    path: Path


@dataclass(eq=False)
class RenderFailedError(SceneError):
    TEMPLATE: ClassVar[str] = "render failed with exit code {exit_code}: {log}"

    exit_code: int
    log: str


@dataclass(eq=False)
class RenderTimeoutError(SceneError):
    TEMPLATE: ClassVar[str] = "render exceeded {seconds:.0f}s"

    seconds: float


@dataclass(eq=False)
class OutputMissingError(SceneError):
    TEMPLATE: ClassVar[str] = "render produced no {name}"

    name: str
