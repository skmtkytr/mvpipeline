"""wav の連結と無音挿入。標準ライブラリ wave のみでサンプル精度を担保する。

連結の各クリップ尺は audio_query 由来の秒数と一致するため、字幕 Cue とずれない。
"""

from __future__ import annotations

import io
import wave
from pathlib import Path


def _read_wav(data: bytes) -> tuple[wave._wave_params, bytes]:
    with wave.open(io.BytesIO(data), "rb") as w:
        return w.getparams(), w.readframes(w.getnframes())


def wav_duration(data: bytes) -> float:
    """wavバイト列の実再生秒数。合成済みクリップから厳密な尺を得る(推定でなく実測)。"""
    with wave.open(io.BytesIO(data), "rb") as w:
        return w.getnframes() / w.getframerate()


def _silence_frames(params: "wave._wave_params", seconds: float) -> bytes:
    n = int(round(seconds * params.framerate))
    return b"\x00" * (n * params.nchannels * params.sampwidth)


def concat_wavs(
    clips: list[bytes],
    gap: float = 0.3,
    out_path: str | Path | None = None,
) -> bytes:
    """wavバイト列を gap 秒の無音を挟んで連結。最初のクリップのフォーマットに揃える。"""
    if not clips:
        raise ValueError("no clips to concat")

    params, first = _read_wav(clips[0])
    sil = _silence_frames(params, gap)

    out = io.BytesIO()
    with wave.open(out, "wb") as w:
        w.setparams(params)
        w.writeframes(first)
        for clip in clips[1:]:
            p, frames = _read_wav(clip)
            if (p.framerate, p.nchannels, p.sampwidth) != (
                params.framerate,
                params.nchannels,
                params.sampwidth,
            ):
                raise ValueError("clip format mismatch; all clips must share format")
            w.writeframes(sil)
            w.writeframes(frames)

    blob = out.getvalue()
    if out_path is not None:
        Path(out_path).write_bytes(blob)
    return blob
