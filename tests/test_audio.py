import io
import wave

import pytest

from mvpipeline.audio import concat_wavs, wav_duration
from mvpipeline.timing.from_query import build_cues


def make_wav(seconds: float, framerate: int = 24000, nchannels: int = 1, sampwidth: int = 2) -> bytes:
    n = int(seconds * framerate)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(nchannels)
        w.setsampwidth(sampwidth)
        w.setframerate(framerate)
        w.writeframes(b"\x01\x00" * n)
    return buf.getvalue()


def wav_seconds(data: bytes) -> float:
    with wave.open(io.BytesIO(data), "rb") as w:
        return w.getnframes() / w.getframerate()


def test_concat_length_includes_gaps():
    clips = [make_wav(1.0), make_wav(2.0), make_wav(0.5)]
    out = concat_wavs(clips, gap=0.3)
    # 1.0 + 0.3 + 2.0 + 0.3 + 0.5 = 4.1
    assert wav_seconds(out) == pytest.approx(4.1, abs=1e-3)


def test_concat_zero_gap():
    out = concat_wavs([make_wav(1.0), make_wav(1.0)], gap=0.0)
    assert wav_seconds(out) == pytest.approx(2.0, abs=1e-3)


def test_concat_single_clip():
    out = concat_wavs([make_wav(1.0)], gap=0.5)
    assert wav_seconds(out) == pytest.approx(1.0, abs=1e-3)


def test_concat_empty_raises():
    with pytest.raises(ValueError):
        concat_wavs([])


def test_concat_format_mismatch_raises():
    with pytest.raises(ValueError):
        concat_wavs([make_wav(1.0, framerate=24000), make_wav(1.0, framerate=44100)])


def test_concat_writes_file(tmp_path):
    out_path = tmp_path / "o.wav"
    concat_wavs([make_wav(1.0)], out_path=out_path)
    assert out_path.exists()


def test_wav_duration_matches_source():
    assert wav_duration(make_wav(1.5)) == pytest.approx(1.5, abs=1e-3)


def test_cue_timeline_matches_concatenated_audio():
    """字幕Cueの最終endが連結wavの実尺と一致する = 音声と字幕がずれない、の保証。"""
    clips = [make_wav(1.0), make_wav(2.0), make_wav(0.5)]
    gap = 0.3
    durations = [wav_duration(c) for c in clips]
    cues = build_cues(list(zip("ABC", durations)), gap=gap)
    audio = concat_wavs(clips, gap=gap)
    assert cues[-1].end == pytest.approx(wav_duration(audio), abs=1e-3)
