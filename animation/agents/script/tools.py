from agents import RunContextWrapper, function_tool

from animation.agents.models import ProblemReport
from animation.agents.script.context import ScriptContext
from animation.agents.script.models import Script
from animation.agents.tool_errors import tool_error


@function_tool(failure_error_function=tool_error)
def save_script(ctx: RunContextWrapper[ScriptContext], script: Script) -> str:
    """Save the whole script. Returns the problems to fix; an empty list means it is saved."""
    problems = ctx.context.save(script)
    return ProblemReport(problems=problems).model_dump_json()


SCRIPT_TOOLS = [save_script]
