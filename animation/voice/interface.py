from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class Speech:
    audio: bytes  # WAV
    seconds: float


class Voice(ABC):
    @abstractmethod
    async def speak(self, text: str) -> Speech:
        """Read ``text`` aloud. Raise ``SpeechFailedError`` when the voice cannot."""
