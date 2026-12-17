from pathlib import Path

from jinja2 import (
    Environment,
    FileSystemLoader,
    StrictUndefined,
    TemplateError,
    TemplateNotFound,
    UndefinedError,
    select_autoescape,
)

from animation.templating.exceptions import (
    TemplateMissingError,
    TemplateRenderError,
    TemplateVariableMissingError,
)


class TextTemplates:
    """Render the Jinja2 templates of one directory.

    Templates that end in ``.html.j2`` or ``.xml.j2`` escape every value. Other templates do not.
    """

    def __init__(self, directory: Path) -> None:
        self._directory = directory
        self._env = Environment(
            loader=FileSystemLoader(directory),
            undefined=StrictUndefined,
            trim_blocks=True,
            lstrip_blocks=True,
            autoescape=select_autoescape(("html.j2", "xml.j2"), default_for_string=False),
        )

    def render(self, template: str, /, **context: object) -> str:
        try:
            return self._env.get_template(template).render(**context)
        except TemplateNotFound as error:
            raise TemplateMissingError(template, str(self._directory)) from error
        except UndefinedError as error:
            raise TemplateVariableMissingError(template, str(error)) from error
        except TemplateError as error:
            raise TemplateRenderError(template, str(error)) from error
