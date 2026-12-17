# animation

Turn a topic into a short vertical explainer video, with a voice and subtitles. The videos are in Vietnamese.

## Examples

12-second excerpts from generated videos, without sound.

| Consistent hashing | KV cache | Load balancer | LoRA | Speculative decoding |
|---|---|---|---|---|
| <img src="examples/gifs/consistent-hashing.gif" width="180" alt="Consistent hashing"> | <img src="examples/gifs/kv-cache.gif" width="180" alt="KV cache"> | <img src="examples/gifs/load-balancer.gif" width="180" alt="Load balancer"> | <img src="examples/gifs/lora.gif" width="180" alt="LoRA"> | <img src="examples/gifs/speculative-decoding.gif" width="180" alt="Speculative decoding"> |

## Needs

- macOS (`sandbox-exec` and `say`)
- [uv](https://docs.astral.sh/uv/)
- Chrome or Chromium, to draw the diagrams
- An Azure OpenAI resource

## Run

```bash
uv sync
cp .env.example .env    # fill in the Azure values
```

There is no CLI. [scripts/make_video.py](./scripts/make_video.py) writes the script and builds the video in one go; it stops when the script has problems. Run it again to continue: it keeps a script that already exists, so you can edit `runs/<name>/script.yaml` first. Delete that file to have it written again.


```bash
uv run python scripts/make_video.py "Speculative decoding"
```

To read and edit the script before the build, call the pipelines from your own script:

```python
import asyncio

from animation.container import Container
from animation.pipeline.build.models import BuildRequest
from animation.pipeline.script.models import ScriptRequest
from animation.settings import Settings


async def main() -> None:
    settings = Settings()
    async with Container(settings) as container:
        # Write the script, then read runs/<name>/script.md.
        written = await container.script_pipeline.write(
            ScriptRequest(topic="Speculative decoding", name=None, replace=False)
        )
    # Make the video in a new container: usage and the call limit are counted per container.
    # Set final=settings.final_frame for 1080x1920.
    async with Container(settings) as container:
        await container.build_pipeline.build(
            BuildRequest(name=written.name, draft=settings.draft_frame, final=None)
        )


asyncio.run(main())
```

How it works: [docs/architecture.md](./docs/architecture.md). Rules for changes: [CLAUDE.md](./CLAUDE.md).
