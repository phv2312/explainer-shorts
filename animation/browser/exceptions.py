from dataclasses import dataclass
from typing import ClassVar

from animation.exceptions import AppError


@dataclass(eq=False)
class BrowserError(AppError):
    """Base class of the browser errors."""


@dataclass(eq=False)
class ChromeNotFoundError(BrowserError):
    TEMPLATE: ClassVar[str] = "Chrome or Chromium is not installed; set CHROME_PATH"


@dataclass(eq=False)
class ChromeFailedError(BrowserError):
    TEMPLATE: ClassVar[str] = "Chrome gave no result: {detail}"

    detail: str
