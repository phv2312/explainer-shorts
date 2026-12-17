from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from manim import DOWN, ORIGIN, UP, FadeIn, FadeOut, Scene, SVGMobject, VGroup, config

from animation.kit.screen import Screen
from animation.kit.shapes import Card, text, title
from animation.scene.contract import BeatRecord, Manifest, RenderInput, Snapshot


@dataclass(frozen=True)
class Art:
    """A drawing and its named parts. The scene adds text at the ``at-*`` parts."""

    drawing: SVGMobject
    parts: dict[str, VGroup]


class Short(Scene):
    """A video made of scene methods, one for each ``BeatInput.scene``.

    A scene method calls ``say(beat_id)`` and then animates what that line describes. The
    application decides how long each line lasts. Every scene starts from an empty screen.
    """

    breath = 0.9  # silence after each line, so the picture can sink in
    slow = 1.3  # stretches every animation
    tail = 1.2  # hold on the last picture

    def __init__(self, job: RenderInput) -> None:
        super().__init__()
        self.job = job
        self._beats: list[BeatRecord] = []
        self._open: BeatRecord | None = None

    def construct(self) -> None:
        """Run the scene methods in narration order, then write the manifest."""
        for name in dict.fromkeys(beat.scene for beat in self.job.beats.values()):
            getattr(self, name)()
        self._close_beat()
        self.wait(self.tail)
        manifest = Manifest(beats=self._beats, safe_area=self.job.safe_area)
        target = self.job.out_dir / "manifest.json"
        target.write_text(manifest.model_dump_json(), encoding="utf-8")

    def play(self, *animations: Any, **kwargs: Any) -> None:  # noqa: ANN401
        """Play, stretched by ``slow``, and record the screen afterwards."""
        if "run_time" in kwargs:  # wait() also comes through here, without it
            kwargs["run_time"] *= self.slow
        start = self.renderer.time
        before = Screen(self.mobjects).signature()
        super().play(*animations, **kwargs)
        if self._open is None:
            return
        after = Screen(self.mobjects)
        self._open.snapshots.append(
            Snapshot(
                start=start,
                end=self.renderer.time,
                changed=before != after.signature(),
                visible=after.visible,
                extent=after.extent(),
                elements=after.elements(),
            )
        )

    def say(self, beat_id: str) -> None:
        """Finish the previous narration line and start the line ``beat_id``."""
        previous = self._open
        self._close_beat()
        beat = self.job.beats[beat_id]
        # Outside both lines, so a scene rendered alone is timed like in the whole video.
        if previous and previous.scene != beat.scene:
            self.clear_all()
        self._open = BeatRecord(
            id=beat_id,
            scene=beat.scene,
            say=beat.say,
            start=self.renderer.time,
            planned=beat.seconds,
            actual=0,
            snapshots=[],
        )
        if beat.audio:
            self.add_sound(str(beat.audio))

    def remaining(self) -> float:
        """Seconds left of the current line."""
        if self._open is None:
            return 0.0
        return self._open.start + self._open.planned - self.renderer.time

    def clear_all(self, run_time: float = 0.5) -> None:
        """Fade everything on screen out."""
        if self.mobjects:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=run_time)

    def stack(self, heading: str, items: Sequence[tuple[str, str, Sequence[str]]]) -> None:
        """Clear, show ``heading``, then one card per (label, color, lines) over the line."""
        self.clear_all()
        self.play(FadeIn(title(heading)), run_time=0.6)
        cards = []
        for label, color, lines in items:
            body = VGroup(text(label, 36, color), *[text(line, 29) for line in lines])
            body.arrange(DOWN, buff=0.18)
            cards.append(VGroup(Card(8.0, body.height + 0.55, color), body.move_to(ORIGIN)))
        VGroup(*cards).arrange(DOWN, buff=0.35).move_to(UP * 1.0)
        step = max(0.0, self.remaining() - self.breath) / len(cards)
        for card in cards:
            start = self.renderer.time
            self.play(FadeIn(card, shift=UP * 0.3), run_time=0.7)
            rest = step - (self.renderer.time - start)
            if rest > 0.1:
                self.wait(rest)

    def art(self, name: str, ids: Sequence[str], height: float) -> Art:
        """A drawing supplied with the job, scaled to ``height``."""
        drawing = SVGMobject(str(self.job.art_paths[name]))
        drawing.scale_to_fit_height(height)
        return Art(drawing, {part: drawing.id_to_vgroup_dict[part] for part in ids})

    def _close_beat(self) -> None:
        if self._open is None:
            return
        left = self.remaining()
        if left > 1 / config.frame_rate:
            self.wait(left)
        self._open.actual = self.renderer.time - self._open.start
        self._beats.append(self._open)
        self._open = None
