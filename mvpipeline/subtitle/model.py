"""字幕の共通中間表現。系統A・Bは最終的にここ(Cue列)へ落ちる。"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Cue:
    """1つのテロップ/字幕。時刻は秒。"""

    start: float
    end: float
    text: str
    style: str = "Default"

    def __post_init__(self) -> None:
        if self.end < self.start:
            raise ValueError(f"cue end {self.end} < start {self.start}")

    @property
    def duration(self) -> float:
        return self.end - self.start


@dataclass
class Subtitle:
    """Cue列 + 映像メタ。レンダリングの入力。"""

    cues: list[Cue] = field(default_factory=list)
    width: int = 1920
    height: int = 1080

    def shift(self, seconds: float) -> "Subtitle":
        return Subtitle(
            cues=[Cue(c.start + seconds, c.end + seconds, c.text, c.style) for c in self.cues],
            width=self.width,
            height=self.height,
        )
