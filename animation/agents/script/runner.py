import structlog
from agents import Agent

from animation.agents.exceptions import CallLimitError, ModelRunFailedError, NoScriptSavedError
from animation.agents.runner import ModelRuns
from animation.agents.script.context import ScriptContext
from animation.agents.script.models import Draft

MAX_TURNS = 4  # the first script and three repairs

logger = structlog.get_logger()


class ScriptWriter:
    def __init__(self, agent: Agent[ScriptContext], runs: ModelRuns) -> None:
        self._agent = agent
        self._runs = runs

    async def write(self, topic: str) -> Draft:
        context = ScriptContext(topic)
        try:
            await self._runs.run(
                self._agent, topic, context=context, stage="script", max_turns=MAX_TURNS
            )
        except (CallLimitError, ModelRunFailedError) as error:
            # A draft with problems is still worth a person's edit.
            if context.script is None:
                raise
            logger.warning("script_run_stopped", reason=str(error))
        if context.script is None:
            raise NoScriptSavedError
        script = context.script.model_copy(update={"topic": topic})
        return Draft(script=script, problems=script.problems())
