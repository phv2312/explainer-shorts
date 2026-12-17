from animation.agents.runner import ModelRuns
from animation.agents.script.prompts import ScriptPrompts
from animation.agents.script.runner import ScriptWriter
from animation.pipeline.exceptions import ScriptExistsError
from animation.pipeline.repositories import RunRepository
from animation.pipeline.script.models import ScriptRequest, ScriptResult


class ScriptPipeline:
    def __init__(
        self,
        runs: RunRepository,
        writer: ScriptWriter,
        prompts: ScriptPrompts,
        model_runs: ModelRuns,
    ) -> None:
        self._runs = runs
        self._writer = writer
        self._prompts = prompts
        self._model_runs = model_runs

    async def write(self, request: ScriptRequest) -> ScriptResult:
        name = request.run_name
        if await self._runs.has_script(name) and not request.replace:
            raise ScriptExistsError(name)
        try:
            draft = await self._writer.write(request.topic)
        finally:
            # Failed runs cost money too.
            await self._runs.append_usage(name, self._model_runs.usage)
        markdown = self._prompts.markdown(draft.script)
        await self._runs.save_script(name, draft.script, markdown)
        return ScriptResult(name=name, draft=draft)
