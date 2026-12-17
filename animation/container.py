import sys
from contextlib import AsyncExitStack
from functools import cached_property
from pathlib import Path
from typing import Self

from agents import ModelSettings, OpenAIResponsesModel, RunConfig
from openai import AsyncAzureOpenAI
from openai.types.shared import Reasoning

from animation.agents.illustration.factories import build_illustration_agent
from animation.agents.illustration.prompts import IllustrationPrompts
from animation.agents.illustration.runner import Illustrator
from animation.agents.runner import ModelRuns
from animation.agents.scene.factories import build_scene_agent
from animation.agents.scene.prompts import ScenePrompts
from animation.agents.scene.runner import SceneWriter
from animation.agents.script.factories import build_script_agent
from animation.agents.script.prompts import ScriptPrompts
from animation.agents.script.runner import ScriptWriter
from animation.browser.chrome import Chrome
from animation.pipeline.build.services import BuildPipeline
from animation.pipeline.exceptions import ConfigMissingError
from animation.pipeline.render.services import RenderPipeline
from animation.pipeline.repositories import RunRepository, SourceRepository
from animation.pipeline.script.services import ScriptPipeline
from animation.scene.impl.local import LocalSceneEngine
from animation.scene.interface import SceneEngine
from animation.settings import Settings
from animation.storages.local import LocalStorage
from animation.templating.services import TextTemplates
from animation.voice.impl.local import MacSayVoice
from animation.voice.interface import Voice

PACKAGE_DIR = Path(__file__).parent
AZURE_VARIABLES = "AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_API_KEY"


class Container:
    """The one place that reads ``Settings`` and picks the implementations."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._stack = AsyncExitStack()

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(self, *exc: object) -> None:
        await self.close()

    async def close(self) -> None:
        await self._stack.aclose()

    @cached_property
    def openai_client(self) -> AsyncAzureOpenAI:
        azure = self._settings.azure
        if not azure.endpoint or not azure.api_key:
            raise ConfigMissingError(AZURE_VARIABLES)
        client = AsyncAzureOpenAI(
            api_key=azure.api_key.get_secret_value(),
            azure_endpoint=azure.endpoint,
            api_version=azure.api_version,
            timeout=self._settings.llm_timeout_s,
            max_retries=2,
        )
        self._stack.push_async_callback(client.close)
        return client

    @cached_property
    def run_config(self) -> RunConfig:
        model = OpenAIResponsesModel(
            model=self._settings.azure.deployment, openai_client=self.openai_client
        )
        effort = self._settings.azure.reasoning_effort
        settings = ModelSettings(reasoning=Reasoning(effort=effort)) if effort else None
        return RunConfig(model=model, model_settings=settings, tracing_disabled=True)

    @cached_property
    def model_runs(self) -> ModelRuns:
        return ModelRuns(
            self.run_config,
            self._settings.azure.deployment,
            self._settings.max_llm_calls,
            concurrency=self._settings.concurrency,
        )

    @cached_property
    def chrome(self) -> Chrome:
        return Chrome(executable=self._settings.chrome_path, flags=self._settings.chrome_flags)

    @cached_property
    def engine(self) -> SceneEngine:
        return LocalSceneEngine(
            templates=TextTemplates(PACKAGE_DIR / "scene" / "templates"),
            package_dir=PACKAGE_DIR,
            python=Path(sys.executable),
            timeout_s=self._settings.render_timeout_s,
            concurrency=self._settings.concurrency,
        )

    @cached_property
    def voice(self) -> Voice | None:
        return MacSayVoice(self._settings.voice) if self._settings.voice else None

    @cached_property
    def runs(self) -> RunRepository:
        return RunRepository(LocalStorage(self._settings.runs_dir))

    def source(self, directory: Path) -> SourceRepository:
        return SourceRepository(LocalStorage(directory))

    @cached_property
    def script_writer(self) -> ScriptWriter:
        return ScriptWriter(build_script_agent(), self.model_runs)

    @cached_property
    def illustrator(self) -> Illustrator:
        return Illustrator(
            build_illustration_agent(), self.model_runs, self.chrome, IllustrationPrompts()
        )

    @cached_property
    def scene_writer(self) -> SceneWriter:
        return SceneWriter(
            agent=build_scene_agent(),
            runs=self.model_runs,
            engine=self.engine,
            prompts=ScenePrompts(),
            frame=self._settings.draft_frame,
            safe_area=self._settings.safe_area,
        )

    @cached_property
    def script_pipeline(self) -> ScriptPipeline:
        return ScriptPipeline(
            runs=self.runs,
            writer=self.script_writer,
            prompts=ScriptPrompts(),
            model_runs=self.model_runs,
        )

    @cached_property
    def render_pipeline(self) -> RenderPipeline:
        return RenderPipeline(
            runs=self.runs, engine=self.engine, safe_area=self._settings.safe_area
        )

    @cached_property
    def build_pipeline(self) -> BuildPipeline:
        return BuildPipeline(
            runs=self.runs,
            illustrator=self.illustrator,
            scene_writer=self.scene_writer,
            scene_prompts=ScenePrompts(),
            renderer=self.render_pipeline,
            model_runs=self.model_runs,
            voice=self.voice,
        )
