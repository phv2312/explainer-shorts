from dataclasses import dataclass, fields
from typing import ClassVar


@dataclass(eq=False)
class AppError(Exception):
    TEMPLATE: ClassVar[str] = "application error"

    def __str__(self) -> str:
        return self.TEMPLATE.format(**{f.name: getattr(self, f.name) for f in fields(self)})
