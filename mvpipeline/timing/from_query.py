"""系統A: VOICEVOX/AivisSpeech の audio_query から尺・Cue列を導く。

合成wavの長さは audio_query の各 mora 長から決まるため、デコード無しに厳密な時刻が出る。
テロップは「入力1行 = 1音声クリップ = 1 Cue」方式で、原文(漢字)をそのまま表示する。
"""

from __future__ import annotations

from ..subtitle.model import Cue, Subtitle


def query_duration(query: dict) -> float:
    """audio_query 1件の合成wav長(秒)。pre/post + 全mora + pause を speedScale で割る。"""
    speed = query.get("speedScale") or 1.0
    total = (query.get("prePhonemeLength") or 0.0) + (query.get("postPhonemeLength") or 0.0)
    for ap in query.get("accent_phrases", []):
        for mora in ap.get("moras", []):
            total += (mora.get("consonant_length") or 0.0) + (mora.get("vowel_length") or 0.0)
        pause = ap.get("pause_mora")
        if pause:
            total += pause.get("vowel_length") or 0.0
    return total / speed


def build_cues(
    items: list[tuple[str, float]],
    gap: float = 0.3,
    start_offset: float = 0.0,
) -> list[Cue]:
    """(表示テキスト, 尺秒) 列 -> 累積した Cue 列。gap は各クリップ間の無音(秒)。

    Cue の時刻は連結音声の再生位置に一致する(gap も音声側に同量挿入される前提)。
    """
    cues: list[Cue] = []
    t = start_offset
    for text, dur in items:
        cues.append(Cue(start=t, end=t + dur, text=text))
        t += dur + gap
    return cues


def build_subtitle(
    items: list[tuple[str, float]],
    gap: float = 0.3,
    start_offset: float = 0.0,
    width: int = 1920,
    height: int = 1080,
) -> Subtitle:
    return Subtitle(
        cues=build_cues(items, gap=gap, start_offset=start_offset),
        width=width,
        height=height,
    )
