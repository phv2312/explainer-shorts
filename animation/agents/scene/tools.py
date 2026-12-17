import base64
from dataclasses import replace

from agents import RunContextWrapper, ToolOutputImage, ToolOutputText, function_tool

from animation.agents.models import ProblemReport
from animation.agents.scene.context import Attempt, SceneContext
from animation.agents.scene.models import SceneCode
from animation.agents.scene.prompts import ScenePrompts
from animation.agents.tool_errors import tool_error
from animation.scene.exceptions import OutputMissingError, RenderFailedError, RenderTimeoutError


@function_tool(failure_error_function=tool_error)
async def render_scene(ctx: RunContextWrapper[SceneContext], code: str) -> str:
    """Render your scene method. Returns the problems found; an empty list means none."""
    context = ctx.context
    context.forget_render()  # a rejected method must not leave the previous one to be saved
    scene_code = SceneCode(code=code)
    beat_ids = [beat.id for beat in context.scene.beats]
    if problems := scene_code.problems(context.method, beat_ids):
        return ProblemReport(problems=problems).model_dump_json()
    module = ScenePrompts().module([scene_code.code])
    try:
        rendering = await context.engine.render(
            replace(context.source, code=module), context.frame, context.safe_area
        )
    except (RenderFailedError, RenderTimeoutError, OutputMissingError) as error:
        return ProblemReport(problems=[str(error)]).model_dump_json()
    manifest = rendering.manifest.with_safe_area(context.safe_area)
    problems = [f"beat {p.beat}: {p.message}" for p in manifest.problems()]
    context.keep(Attempt(scene_code.code, problems), rendering.frames)
    return ProblemReport(problems=problems).model_dump_json()


@function_tool(failure_error_function=tool_error)
def view_frames(ctx: RunContextWrapper[SceneContext]) -> list[ToolOutputText | ToolOutputImage]:
    """Look at the last frame of every beat in the latest successful render."""
    frames = ctx.context.view()
    if not frames:
        return [ToolOutputText(text="no frames: the latest render failed or there was none")]
    seen: list[ToolOutputText | ToolOutputImage] = []
    for beat_id, png in frames.items():
        url = "data:image/png;base64," + base64.b64encode(png).decode("ascii")
        seen += [ToolOutputText(text=f"beat {beat_id}:"), ToolOutputImage(image_url=url)]
    return seen


@function_tool(failure_error_function=tool_error)
def save_scene(ctx: RunContextWrapper[SceneContext]) -> str:
    """Keep the latest render, after you looked at it, and end the work. Returns the problems."""
    problems = ctx.context.save()
    return ProblemReport(problems=problems).model_dump_json()


SCENE_TOOLS = [render_scene, view_frames, save_scene]
