from dataclasses import dataclass

from animation.scene.contract import Frame


@dataclass(frozen=True)
class BuildRequest:
    name: str
    draft: Frame
    final: Frame | None
