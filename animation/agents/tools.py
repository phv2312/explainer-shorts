from typing import Any

from agents import RunContextWrapper
from agents.agent import ToolsToFinalOutputResult
from agents.tool import FunctionToolResult


def stop_when_saved(
    ctx: RunContextWrapper[Any], results: list[FunctionToolResult]
) -> ToolsToFinalOutputResult:
    saved = ctx.context.saved
    return ToolsToFinalOutputResult(is_final_output=saved, final_output="saved" if saved else None)
