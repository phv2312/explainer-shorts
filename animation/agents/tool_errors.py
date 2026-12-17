from typing import Any

import structlog
from agents import ModelBehaviorError, RunContextWrapper
from pydantic import ValidationError

from animation.agents.exceptions import AgentsError
from animation.exceptions import AppError

GENERIC_TOOL_ERROR = "The tool failed because of an internal error."
logger = structlog.get_logger()


def tool_error(ctx: RunContextWrapper[Any], error: Exception) -> str:
    """Tell the model why a tool call failed, so that it can correct the call.

    Any other ``AppError`` is the machine failing, not the model: it is raised and ends the run,
    so that the model does not spend calls on something it cannot fix.
    """
    if isinstance(error, AgentsError | ModelBehaviorError):
        return str(error)
    if isinstance(error, ValidationError):
        return validation_text(error)
    if isinstance(error, AppError):
        raise error
    logger.error("tool_failed", error_type=type(error).__name__, exc_info=error)
    return GENERIC_TOOL_ERROR


def validation_text(error: ValidationError) -> str:
    parts = []
    for item in error.errors(include_input=False, include_url=False):
        location = ".".join(str(part) for part in item["loc"])
        parts.append(f"{location}: {item['msg']}" if location else item["msg"])
    return "; ".join(parts)
