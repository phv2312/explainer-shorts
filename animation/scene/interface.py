from abc import ABC, abstractmethod
from collections.abc import Mapping
from dataclasses import dataclass, field

from animation.scene.contract import Area, BeatInput, Frame, Manifest


@dataclass(frozen=True)
class SceneSource:
    """What a video is made of."""

    code: str  # defines ``class Video(Short)``
    beats: Mapping[str, BeatInput]  # in narration order; ``audio`` is left unset
    art: Mapping[str, str] = field(default_factory=dict)  # name to SVG
    audio: Mapping[str, bytes] = field(default_factory=dict)  # beat id to WAV


@dataclass(frozen=True)
class Rendering:
    video: bytes
    manifest: Manifest
    frames: Mapping[str, bytes]  # beat id to a PNG of its last moment


class SceneEngine(ABC):
    """Turn scene code into a video. The code is model-written, so an engine must contain it."""

    @abstractmethod
    async def render(self, source: SceneSource, frame: Frame, safe_area: Area) -> Rendering:
        """Raise ``RenderFailedError``, ``RenderTimeoutError`` or ``OutputMissingError``."""
