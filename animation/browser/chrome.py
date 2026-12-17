import asyncio
import io
import os
import shutil
import signal
import tempfile
from collections.abc import Sequence
from contextlib import suppress
from pathlib import Path

from PIL import Image

from animation.browser.exceptions import ChromeFailedError, ChromeNotFoundError

CHROME_CANDIDATES = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
)


class Chrome:
    """Headless Chrome: load a local page, then read its DOM or take a screenshot of it."""

    CHROME_BAR = 160  # headless Chrome gives the page a shorter viewport than the window
    FLAGS = ("--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run")

    def __init__(
        self,
        *,
        executable: str | None = None,
        flags: Sequence[str] = (),
        timeout: float = 40.0,
        concurrency: int = 2,
    ) -> None:
        self._executable = executable  # looked up at the first run, so a missing Chrome fails there
        self._flags = (*self.FLAGS, *flags)
        self._timeout = timeout
        self._gate = asyncio.Semaphore(concurrency)

    @staticmethod
    def find() -> str | None:
        """The path of Chrome or Chromium on this machine, or None."""
        for name in ("google-chrome", "chromium", "chromium-browser"):
            if found := shutil.which(name):
                return found
        return next((c for c in CHROME_CANDIDATES if Path(c).is_file()), None)

    def require(self) -> str:
        """The executable to run. Raise when there is none."""
        executable = self._executable or self.find()
        if executable is None or not Path(executable).is_file():
            raise ChromeNotFoundError
        return executable

    async def dump_dom(self, page: Path) -> str:
        """The DOM of the page after its scripts ran."""
        out, _ = await self._run("--virtual-time-budget=2000", "--dump-dom", page.as_uri())
        return out

    async def screenshot(self, page: Path, width: int, height: int) -> bytes:
        """A PNG of the top-left ``width`` x ``height`` of the page."""
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "shot.png"
            size = f"--window-size={width},{height + self.CHROME_BAR}"
            _, err = await self._run(size, f"--screenshot={target}", page.as_uri())
            if not target.exists():
                raise ChromeFailedError(err[-300:] or "no screenshot")
            out = io.BytesIO()
            with Image.open(target) as shot:
                shot.crop((0, 0, width, height)).save(out, format="PNG")
            return out.getvalue()

    async def _run(self, *args: str) -> tuple[str, str]:
        executable = self.require()
        async with self._gate:
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                process = await asyncio.create_subprocess_exec(
                    executable,
                    *self._flags,
                    f"--user-data-dir={profile}",
                    *args,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                    start_new_session=True,
                )
                try:
                    out, err = await asyncio.wait_for(process.communicate(), self._timeout)
                except TimeoutError as error:
                    raise ChromeFailedError(detail=f"timeout after {self._timeout:g}s") from error
                finally:
                    # The whole group: a helper process can outlive Chrome and hold the pipes.
                    with suppress(ProcessLookupError, PermissionError):
                        os.killpg(process.pid, signal.SIGKILL)
                    await process.wait()
        return out.decode("utf-8", "replace"), err.decode("utf-8", "replace")
