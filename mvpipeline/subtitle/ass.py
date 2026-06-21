"""Cue列 <-> ASS/SRT。pysubs2 を薄く包む。"""

from __future__ import annotations

from pathlib import Path

import pysubs2

from .model import Cue, Subtitle


def _telop_style() -> pysubs2.SSAStyle:
    """テロップ向けデフォルト: 太字・縁取り・下寄せ。"""
    st = pysubs2.SSAStyle()
    st.fontname = "Noto Sans CJK JP"
    st.fontsize = 60
    st.bold = True
    st.primarycolor = pysubs2.Color(255, 255, 255)
    st.outlinecolor = pysubs2.Color(0, 0, 0)
    st.outline = 3
    st.shadow = 1
    st.alignment = pysubs2.Alignment.BOTTOM_CENTER
    st.marginv = 60
    return st


def to_ssa(sub: Subtitle) -> pysubs2.SSAFile:
    ssa = pysubs2.SSAFile()
    ssa.info["PlayResX"] = str(sub.width)
    ssa.info["PlayResY"] = str(sub.height)
    ssa.styles["Default"] = _telop_style()
    for cue in sub.cues:
        ssa.events.append(
            pysubs2.SSAEvent(
                start=pysubs2.make_time(s=cue.start),
                end=pysubs2.make_time(s=cue.end),
                text=cue.text.replace("\n", r"\N"),
                style=cue.style,
            )
        )
    return ssa


def write_ass(sub: Subtitle, path: str | Path) -> Path:
    path = Path(path)
    to_ssa(sub).save(str(path), format_="ass")
    return path


def write_srt(sub: Subtitle, path: str | Path) -> Path:
    path = Path(path)
    to_ssa(sub).save(str(path), format_="srt")
    return path


def read_subtitle(path: str | Path) -> Subtitle:
    ssa = pysubs2.load(str(path))
    cues = [
        Cue(start=ev.start / 1000.0, end=ev.end / 1000.0, text=ev.plaintext, style=ev.style)
        for ev in ssa
        if not ev.is_comment
    ]
    return Subtitle(cues=cues)
