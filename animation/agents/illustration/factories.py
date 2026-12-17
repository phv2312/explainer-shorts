from agents import Agent, ModelSettings

from animation.agents.illustration.context import DrawingContext
from animation.agents.illustration.prompts import IllustrationPrompts
from animation.agents.illustration.tools import ILLUSTRATION_TOOLS
from animation.agents.tools import stop_when_saved


def build_illustration_agent() -> Agent[DrawingContext]:
    return Agent[DrawingContext](
        name="illustration",
        instructions=IllustrationPrompts().draw_for,
        tools=list(ILLUSTRATION_TOOLS),
        # One step at a time: each tool needs the result of the one before.
        model_settings=ModelSettings(tool_choice="required", parallel_tool_calls=False),
        tool_use_behavior=stop_when_saved,
        reset_tool_choice=False,  # a text reply must not end the run unsaved
    )
