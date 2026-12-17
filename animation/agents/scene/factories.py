from agents import Agent, ModelSettings

from animation.agents.scene.context import SceneContext
from animation.agents.scene.prompts import ScenePrompts
from animation.agents.scene.tools import SCENE_TOOLS
from animation.agents.tools import stop_when_saved


def build_scene_agent() -> Agent[SceneContext]:
    return Agent[SceneContext](
        name="scene",
        instructions=ScenePrompts().write_for,
        tools=list(SCENE_TOOLS),
        model_settings=ModelSettings(tool_choice="required", parallel_tool_calls=False),
        tool_use_behavior=stop_when_saved,
        reset_tool_choice=False,  # only save_scene ends the run
    )
