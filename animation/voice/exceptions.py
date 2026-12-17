from dataclasses import dataclass
from typing import ClassVar

from animation.exceptions import AppError


@dataclass(eq=False)
class VoiceError(AppError):
    """Base class of the voice errors."""


@dataclass(eq=False)
class SpeechFailedError(VoiceError):
    TEMPLATE: ClassVar[str] = "voice '{voice}' failed: {reason}"

    voice: str
    reason: str
