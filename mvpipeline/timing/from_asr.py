"""系統B: ASR(WhisperX等)の word-timestamp を字幕 Cue にまとめる。

WhisperX の align 出力は word ごとに {"word","start","end"} を持つ。これを
最大文字数・最大尺・無音ギャップ・文末記号で分割して読みやすい字幕行にする。
日本語はスペース無しで連結する。
"""

from __future__ import annotations

from ..subtitle.model import Cue, Subtitle

_SENTENCE_END = set("。！？!?")


def words_to_cues(
    words: list[dict],
    max_chars: int = 22,
    max_dur: float = 6.0,
    max_gap: float = 0.5,
    pause_dur: float = 0.5,
    sep: str = "",
) -> list[Cue]:
    """word列 -> Cue列。各wordは start/end を持つ想定(欠損はスキップ)。

    分割の主信号は「ポーズ」。WhisperX の整列は word 間にギャップを作らず、
    無音は直前トークンの尺に吸収されるため、ポーズは2通りで検出する:
      - 次wordとの無音ギャップ > max_gap (ギャップを残すASR向け)
      - この word 自体の尺 >= pause_dur (尺に吸収されるWhisperX向け)
    max_chars/max_dur はポーズが来ない長尺を防ぐキャップ。seg_end も改行点。
    """
    cues: list[Cue] = []
    buf: list[str] = []
    cur_start: float | None = None
    prev_end: float | None = None

    def flush(end: float) -> None:
        nonlocal buf, cur_start
        if buf and cur_start is not None:
            cues.append(Cue(start=cur_start, end=end, text=sep.join(buf)))
        buf = []
        cur_start = None

    for w in words:
        word = (w.get("word") or "").strip()
        start = w.get("start")
        end = w.get("end")
        if not word or start is None or end is None:
            continue

        if cur_start is None:
            cur_start = start
        else:
            prospective = sep.join(buf + [word])
            gap_break = prev_end is not None and (start - prev_end) > max_gap
            len_break = len(prospective) > max_chars
            dur_break = (end - cur_start) > max_dur
            if gap_break or len_break or dur_break:
                flush(prev_end if prev_end is not None else start)
                cur_start = start

        buf.append(word)
        prev_end = end
        # 文末記号 / segment境界 / この語が長い(=末尾に無音を吸収)なら改行
        if (
            (word and word[-1] in _SENTENCE_END)
            or w.get("seg_end")
            or (end - start) >= pause_dur
        ):
            flush(end)
            prev_end = end

    if prev_end is not None:
        flush(prev_end)
    return cues


def build_subtitle(words: list[dict], width: int = 1920, height: int = 1080, **kw) -> Subtitle:
    return Subtitle(cues=words_to_cues(words, **kw), width=width, height=height)
