import base64
import html
import json
import re
import secrets

from agents import RunContextWrapper, ToolOutputImage, ToolOutputText, function_tool

from animation.agents.illustration.context import DrawingContext
from animation.agents.illustration.models import Svg, WrittenDrawing
from animation.agents.illustration.prompts import IllustrationPrompts
from animation.agents.models import ProblemReport
from animation.agents.tool_errors import tool_error
from animation.browser.exceptions import ChromeFailedError

PREVIEW_PX = 720  # the longer side of the picture the model sees
RESULT = re.compile(r'<pre id="measure">(.*?)</pre>', re.DOTALL)


@function_tool(failure_error_function=tool_error)
def write_drawing(ctx: RunContextWrapper[DrawingContext], svg: str) -> str:
    """Write an SVG document to a new file. Returns its path. It does not check or save it."""
    drawing = Svg(svg=svg)
    name = ctx.context.new_name()
    (ctx.context.directory / name).write_text(drawing.svg, encoding="utf-8")
    return WrittenDrawing(path=name).model_dump_json()


@function_tool(failure_error_function=tool_error)
async def check_drawing(
    ctx: RunContextWrapper[DrawingContext], path: str
) -> list[ToolOutputText | ToolOutputImage]:
    """Check a written file in headless Chrome. Returns its problems and its picture."""
    context = ctx.context
    context.require(path)
    drawing = Svg(svg=(context.directory / path).read_text(encoding="utf-8"))
    required = [part.id for part in context.art.ids]
    png = None  # stays None when the drawing is too broken to open
    # Chrome only opens a file that passed the tag and attribute rules.
    if not (problems := drawing.problems(required)):
        drawing = drawing.normalized()
        width, height = context.art.size(PREVIEW_PX)
        page = context.directory / f"{path}.html"
        page.write_text(
            IllustrationPrompts().page(
                drawing.svg,
                width=width,
                height=height,
                required=required,
                nonce=secrets.token_hex(16),
            ),
            encoding="utf-8",
        )
        match = RESULT.search(await context.chrome.dump_dom(page))
        if match is None:
            raise ChromeFailedError(detail="no measurement in the page")
        problems = json.loads(html.unescape(match.group(1)))
        png = await context.chrome.screenshot(page, width, height)
        if not problems:
            context.pass_check(path, drawing)
    text = ProblemReport(problems=problems).model_dump_json()
    output: list[ToolOutputText | ToolOutputImage] = [ToolOutputText(text=text)]
    if png:
        url = "data:image/png;base64," + base64.b64encode(png).decode("ascii")
        output.append(ToolOutputImage(image_url=url))
    return output


@function_tool(failure_error_function=tool_error)
def save_drawing(ctx: RunContextWrapper[DrawingContext], path: str) -> str:
    """Keep a checked file as the final drawing and end the work. Returns the problems, if any."""
    problems = ctx.context.save(path)
    return ProblemReport(problems=problems).model_dump_json()


ILLUSTRATION_TOOLS = [write_drawing, check_drawing, save_drawing]
