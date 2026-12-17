from dataclasses import dataclass
from typing import ClassVar

from animation.exceptions import AppError


@dataclass(eq=False)
class TemplatingError(AppError):
    """Base class of the template errors."""


@dataclass(eq=False)
class TemplateMissingError(TemplatingError):
    TEMPLATE: ClassVar[str] = "template {name} not found in {directory}"

    name: str
    directory: str


@dataclass(eq=False)
class TemplateVariableMissingError(TemplatingError):
    TEMPLATE: ClassVar[str] = "template {name} needs a value: {detail}"

    name: str
    detail: str


@dataclass(eq=False)
class TemplateRenderError(TemplatingError):
    TEMPLATE: ClassVar[str] = "cannot render template {name}: {reason}"

    name: str
    reason: str
