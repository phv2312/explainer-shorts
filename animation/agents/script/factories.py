from agents import Agent, ModelSettings

from animation.agents.script.context import ScriptContext
from animation.agents.script.prompts import ScriptPrompts
from animation.agents.script.tools import SCRIPT_TOOLS
from animation.agents.tools import stop_when_saved


def build_script_agent() -> Agent[ScriptContext]:
    return Agent[ScriptContext](
        name="script",
        instructions=ScriptPrompts().write_for,
        tools=list(SCRIPT_TOOLS),
        model_settings=ModelSettings(tool_choice=SCRIPT_TOOLS[0].name, parallel_tool_calls=False),
        tool_use_behavior=stop_when_saved,
        reset_tool_choice=False,  # a text reply must not end the run unsaved
    )
