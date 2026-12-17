import importlib.util
import shutil
import sys
from pathlib import Path

from manim import config

from animation.kit import theme
from animation.kit.short import Short
from animation.scene.contract import RenderInput


def main(job_path: str) -> None:
    """Render the job written at ``job_path``."""
    job = RenderInput.model_validate_json(Path(job_path).read_bytes())
    config.pixel_width = job.frame.width_px
    config.pixel_height = job.frame.height_px
    config.frame_width = job.frame.width
    config.frame_height = job.frame.height
    config.frame_rate = job.frame.fps
    config.background_color = theme.BACKGROUND
    config.media_dir = str(job.out_dir.parent / "media")
    config.disable_caching = True
    config.progress_bar = "none"
    config.verbosity = "WARNING"

    video = _load_video(job.scene_path)(job)
    video.render()
    shutil.move(video.renderer.file_writer.movie_file_path, job.out_dir / "video.mp4")


def _load_video(path: Path) -> type[Short]:
    spec = importlib.util.spec_from_file_location("scene_code", path)
    if spec is None or spec.loader is None:
        message = f"cannot load {path}"
        raise ImportError(message)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.Video
