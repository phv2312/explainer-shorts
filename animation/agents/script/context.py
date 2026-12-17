from dataclasses import dataclass

from animation.agents.script.models import Script


@dataclass
class ScriptContext:
    topic: str
    script: Script | None = None
    saved: bool = False

    def save(self, script: Script) -> list[str]:
        """Keep the latest script; it counts as saved when it has no problem."""
        self.script = script
        problems = script.problems()
        self.saved = not problems
        return problems
