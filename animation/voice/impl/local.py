import asyncio
import io
import re
import tempfile
import wave
from pathlib import Path

from animation.voice.exceptions import SpeechFailedError
from animation.voice.interface import Speech, Voice

SAY = "/usr/bin/say"


class MacSayVoice(Voice):
    """A voice built into macOS: free and offline. ``say -v '?'`` lists them."""

    def __init__(self, voice: str, timeout_s: float = 60) -> None:
        self._voice = voice
        self._timeout_s = timeout_s

    async def speak(self, text: str) -> Speech:
        # say exits 0 for an unknown voice and reads with the system default instead.
        listing = await self._say(["-v", "?"])
        # A line looks like "Linh (Vietnamese (Vietnam))  vi_VN    # ..."
        line = rf"^{re.escape(self._voice)}(\s\(.*\))?\s+[a-z]{{2}}_"
        if not re.search(line, listing.decode(errors="replace"), re.MULTILINE):
            raise SpeechFailedError(self._voice, "not installed; see `say -v '?'`")
        with tempfile.TemporaryDirectory(prefix="animation-voice-") as folder:
            path = Path(folder) / "speech.wav"
            options = ["-v", self._voice, "-f", "-", "-o", str(path)]
            options += ["--file-format=WAVE", "--data-format=LEI16@44100"]
            await self._say(options, text.encode())
            audio = await asyncio.to_thread(path.read_bytes)
        with wave.open(io.BytesIO(audio)) as data:
            return Speech(audio=audio, seconds=data.getnframes() / data.getframerate())

    async def _say(self, options: list[str], stdin: bytes | None = None) -> bytes:
        pipe = asyncio.subprocess.PIPE
        try:
            process = await asyncio.create_subprocess_exec(
                SAY, *options, stdin=pipe, stdout=pipe, stderr=pipe
            )
            output, errors = await asyncio.wait_for(process.communicate(stdin), self._timeout_s)
        except (OSError, TimeoutError) as error:
            raise SpeechFailedError(self._voice, str(error) or "timeout") from error
        if process.returncode != 0:
            raise SpeechFailedError(self._voice, errors.decode(errors="replace").strip())
        return output
