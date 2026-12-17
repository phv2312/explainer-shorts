import asyncio
import time
from typing import Any

import structlog
from agents import Agent, RunConfig, RunContextWrapper, RunHooks, Runner
from agents.exceptions import AgentsException, MaxTurnsExceeded
from agents.items import ModelResponse, TResponseInputItem
from openai import OpenAIError

from animation.agents.exceptions import CallLimitError, ModelRunFailedError
from animation.agents.models import Usage
from animation.exceptions import AppError

logger = structlog.get_logger()


class ModelRuns:
    """Run the agents of one command: one call limit and one usage list for all of them."""

    def __init__(
        self, run_config: RunConfig, model: str, max_calls: int, *, concurrency: int
    ) -> None:
        self._gate = asyncio.Semaphore(concurrency)
        self._run_config = run_config
        self._model = model
        self._max_calls = max_calls
        self._calls = 0
        self._usage: list[Usage] = []

    @property
    def usage(self) -> list[Usage]:
        return list(self._usage)

    async def run[T](
        self, agent: Agent[T], message: str, *, context: T, stage: str, max_turns: int
    ) -> None:
        """Run the agent. The result is what its tools saved in ``context``."""
        async with self._gate:
            try:
                await Runner.run(
                    agent,
                    message,
                    context=context,
                    max_turns=max_turns,
                    run_config=self._run_config,
                    hooks=_Meter(self, stage),
                )
            except MaxTurnsExceeded:
                logger.warning("model_run_out_of_turns", stage=stage, max_turns=max_turns)
            except (AgentsException, OpenAIError) as error:
                # The SDK wraps what a tool raised; give the caller the machine's own error.
                if isinstance(error.__cause__, AppError):
                    raise error.__cause__ from None
                raise ModelRunFailedError(stage, str(error)) from error

    def count_call(self) -> None:
        if self._calls >= self._max_calls:
            raise CallLimitError(self._max_calls)
        self._calls += 1

    def record(self, stage: str, response: ModelResponse, seconds: float) -> None:
        usage = Usage(
            stage=stage,
            model=self._model,
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
            seconds=round(seconds, 1),
        )
        self._usage.append(usage)
        logger.info("llm_call_finished", **usage.model_dump())


class _Meter(RunHooks[Any]):
    def __init__(self, runs: ModelRuns, stage: str) -> None:
        self._runs = runs
        self._stage = stage
        self._start = 0.0

    async def on_llm_start(
        self,
        context: RunContextWrapper[Any],
        agent: Agent[Any],
        system_prompt: str | None,
        input_items: list[TResponseInputItem],
    ) -> None:
        self._runs.count_call()
        logger.info("llm_call_started", stage=self._stage)
        self._start = time.monotonic()

    async def on_llm_end(
        self, context: RunContextWrapper[Any], agent: Agent[Any], response: ModelResponse
    ) -> None:
        self._runs.record(self._stage, response, time.monotonic() - self._start)
