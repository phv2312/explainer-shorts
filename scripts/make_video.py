import asyncio
import sys

from animation.container import Container
from animation.pipeline.build.models import BuildRequest
from animation.pipeline.script.models import ScriptRequest
from animation.settings import Settings


async def make_video(topic: str) -> None:
    settings = Settings()
    request = ScriptRequest(topic=topic, name=None, replace=False)
    name = request.run_name
    folder = settings.runs_dir.resolve() / name
    async with Container(settings) as container:
        # A script from an earlier run is kept: it may have been edited by hand.
        if await container.runs.has_script(name):
            sys.stdout.write(f"using the script at {folder / 'script.yaml'}\n")
            found = (await container.runs.load_script(name)).problems()
        else:
            found = (await container.script_pipeline.write(request)).draft.problems
    if found:
        # A video from a broken script is money wasted.
        problems = "\n".join(f"  {problem}" for problem in found)
        sys.exit(f"the script has problems, see {folder / 'script.yaml'}:\n{problems}")

    # A new container: usage and the call limit are counted per container.
    async with Container(settings) as container:
        result = await container.build_pipeline.build(
            BuildRequest(name=name, draft=settings.draft_frame, final=None)
        )

    sys.stdout.write(f"video: {folder / 'video.mp4'} ({result.seconds:.0f}s)\n")
    for name in result.missing_art:
        sys.stdout.write(f"warning: no drawing for '{name}'\n")
    for problem in result.problems:
        sys.stdout.write(f"problem: {problem.scene}/{problem.beat}: {problem.message}\n")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit('usage: uv run python scripts/make_video.py "<topic>"')
    asyncio.run(make_video(sys.argv[1]))
