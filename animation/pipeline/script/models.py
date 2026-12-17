import re
import unicodedata
from dataclasses import dataclass

from animation.agents.script.models import Draft


@dataclass(frozen=True)
class ScriptRequest:
    topic: str
    name: str | None
    replace: bool

    @property
    def run_name(self) -> str:
        if self.name:
            return self.name
        plain = unicodedata.normalize("NFKD", self.topic.lower().replace("đ", "d"))
        ascii_only = plain.encode("ascii", "ignore").decode()
        return re.sub(r"[^a-z0-9]+", "-", ascii_only).strip("-")[:60]


@dataclass(frozen=True)
class ScriptResult:
    name: str
    draft: Draft
