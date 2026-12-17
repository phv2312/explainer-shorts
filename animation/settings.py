from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from animation.scene.contract import Area, Frame


class AzureOpenAISettings(BaseSettings):
    """Azure OpenAI connection. Read from ``AZURE_OPENAI_*`` variables or from ``.env``."""

    model_config = SettingsConfigDict(
        env_prefix="AZURE_OPENAI_", env_file=".env", extra="ignore", frozen=True
    )

    # Optional: rendering an existing source needs no key.
    endpoint: str | None = None
    api_key: SecretStr | None = None
    api_version: str = "2025-04-01-preview"
    deployment: str = "gpt-6.2-sol"
    reasoning_effort: Literal["none", "minimal", "low", "medium", "high", "xhigh"] | None = None


class Settings(BaseSettings):
    """Application settings. Read from ``ANIMATION_*`` variables or from ``.env``."""

    model_config = SettingsConfigDict(
        env_prefix="ANIMATION_", env_file=".env", extra="ignore", frozen=True
    )

    azure: AzureOpenAISettings = Field(default_factory=AzureOpenAISettings)
    voice: str = "Linh"  # a macOS voice; empty for a silent video
    max_llm_calls: int = 150
    concurrency: int = Field(default=2, gt=0)  # agent runs, and renders, at the same time
    llm_timeout_s: float = 900
    runs_dir: Path = Path("runs")
    render_timeout_s: float = 900
    chrome_path: str | None = Field(default=None, validation_alias="CHROME_PATH")
    chrome_flags: list[str] = Field(default_factory=list)  # JSON list, e.g. ["--no-sandbox"]
    draft_frame: Frame = Frame(width_px=540, height_px=960, fps=15, width=9, height=16)
    final_frame: Frame = Frame(width_px=1080, height_px=1920, fps=30, width=9, height=16)
    safe_area: Area = Area(left=-4.2, right=4.2, bottom=-4.0, top=6.4)
