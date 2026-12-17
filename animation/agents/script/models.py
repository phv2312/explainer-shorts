import re
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass
from typing import ClassVar

from pydantic import BaseModel

NAME = re.compile(r"[a-z][a-z0-9_]*")
ASPECT = re.compile(r"(\d{1,4}):(\d{1,4})")


class ArtPart(BaseModel):
    id: str
    description: str


class ArtSpec(BaseModel):
    name: str
    idea: str
    ids: list[ArtPart]
    aspect: str
    height: float

    MIN_RATIO: ClassVar[float] = 0.25
    MAX_RATIO: ClassVar[float] = 4
    MAX_HEIGHT: ClassVar[float] = 16
    MAX_PARTS: ClassVar[int] = 10

    @property
    def ratio(self) -> float | None:
        """Width over height, or ``None`` when ``aspect`` is not a usable ``W:H``."""
        match = ASPECT.fullmatch(self.aspect)
        if not match or not int(match[2]):
            return None
        ratio = int(match[1]) / int(match[2])
        return ratio if self.MIN_RATIO <= ratio <= self.MAX_RATIO else None

    def size(self, longest: int) -> tuple[int, int]:
        """Width and height in pixels of a picture whose longer side is ``longest``."""
        ratio = self.ratio or 1.0
        if ratio >= 1:
            return longest, round(longest / ratio)
        return round(longest * ratio), longest

    def problems(self) -> list[str]:
        found = []
        if self.ratio is None:
            found.append(f"art '{self.name}': aspect must be width:height, from 1:4 to 4:1")
        if not 0 < self.height <= self.MAX_HEIGHT:
            found.append(f"art '{self.name}': height must be > 0 and at most {self.MAX_HEIGHT:.0f}")
        if not self.ids:
            found.append(f"art '{self.name}' has no parts in ids")
        return found


class Beat(BaseModel):
    SYLLABLES_PER_SECOND: ClassVar[float] = 3.2
    BREATH: ClassVar[float] = 0.9
    MAX_WORDS: ClassVar[int] = 45
    MAX_SCREEN_WORDS: ClassVar[int] = 35

    id: str
    say: str
    on_screen: str

    @property
    def words(self) -> int:
        return len(self.say.split())

    @property
    def seconds(self) -> float:
        return round(self.words / self.SYLLABLES_PER_SECOND + self.BREATH, 1)


class SceneSpec(BaseModel):
    id: str
    beats: list[Beat]
    art: ArtSpec | None


class Script(BaseModel):
    MIN_SECONDS: ClassVar[float] = 60
    MAX_SECONDS: ClassVar[float] = 170  # the real voice runs a little longer: under 3 minutes
    MAX_SCENES: ClassVar[int] = 12
    MAX_ART_SCENES: ClassVar[int] = 3

    topic: str
    computations: list[str]
    sources: list[str]
    scenes: list[SceneSpec]

    @property
    def beats(self) -> list[Beat]:
        return [beat for scene in self.scenes for beat in scene.beats]

    @property
    def words(self) -> int:
        return sum(beat.words for beat in self.beats)

    @property
    def seconds(self) -> float:
        return sum(beat.seconds for beat in self.beats)

    def problems(self) -> list[str]:
        return list(self._findings())

    def name_problems(self) -> list[str]:
        arts = [scene.art for scene in self.scenes if scene.art]
        names = [scene.id for scene in self.scenes] + [beat.id for beat in self.beats]
        names += [art.name for art in arts] + [part.id for art in arts for part in art.ids]
        found = [f"name '{n}' must be snake_case ASCII" for n in names if not NAME.fullmatch(n)]
        for kind, ids in (("scene", self.scenes), ("beat", self.beats)):
            for name, count in Counter(item.id for item in ids).items():
                if count > 1:
                    found.append(f"{kind} id '{name}' is duplicated")
        for name, count in Counter(art.name for art in arts).items():
            if count > 1:
                found.append(f"art name '{name}' is duplicated")
        return found

    def source_problems(self) -> list[str]:
        """What stops a build, also for a script that a person edited."""
        arts = [scene.art for scene in self.scenes if scene.art]
        return self.name_problems() + [problem for art in arts for problem in art.problems()]

    def _findings(self) -> Iterator[str]:
        if not self.MIN_SECONDS <= self.seconds <= self.MAX_SECONDS:
            yield (
                f"the video is estimated at {self.seconds:.0f} seconds, it must be from "
                f"{self.MIN_SECONDS:.0f} to {self.MAX_SECONDS:.0f} seconds"
            )
        yield from self.source_problems()
        for art in (scene.art for scene in self.scenes if scene.art):
            if len(art.ids) > art.MAX_PARTS:
                yield f"art '{art.name}' has {len(art.ids)} parts, at most {art.MAX_PARTS}"
        arts = [scene.art for scene in self.scenes if scene.art]
        if len(self.scenes) > self.MAX_SCENES:
            yield f"there are {len(self.scenes)} scenes, at most {self.MAX_SCENES}"
        if any(not scene.beats for scene in self.scenes):
            yield "a scene has no beats"
        if len(arts) > self.MAX_ART_SCENES:
            yield f"{len(arts)} scenes have art, at most {self.MAX_ART_SCENES}"
        for beat in self.beats:
            if beat.words > beat.MAX_WORDS:
                yield f"beat '{beat.id}' has {beat.words} words, at most {beat.MAX_WORDS}"
        for beat in self.beats:
            if (count := len(beat.on_screen.split())) > beat.MAX_SCREEN_WORDS:
                yield (
                    f"on_screen of beat '{beat.id}' has {count} words, "
                    f"at most {beat.MAX_SCREEN_WORDS}"
                )
        if not self.computations:
            yield "computations is missing the calculations"


@dataclass(frozen=True)
class Draft:
    script: Script
    problems: list[str]
