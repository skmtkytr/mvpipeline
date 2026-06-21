import pytest

from mvpipeline.subtitle.ass import read_subtitle, write_ass, write_srt
from mvpipeline.subtitle.model import Cue, Subtitle


def test_cue_rejects_negative_duration():
    with pytest.raises(ValueError):
        Cue(start=2.0, end=1.0, text="bad")


def test_cue_duration():
    assert Cue(1.0, 3.5, "x").duration == pytest.approx(2.5)


def test_subtitle_shift():
    sub = Subtitle(cues=[Cue(1.0, 2.0, "a")])
    shifted = sub.shift(5.0)
    assert shifted.cues[0].start == 6.0 and shifted.cues[0].end == 7.0
    assert sub.cues[0].start == 1.0  # 元は不変


def test_ass_roundtrip(tmp_path):
    sub = Subtitle(cues=[Cue(0.0, 1.5, "こんにちは"), Cue(2.0, 3.0, "世界")])
    path = write_ass(sub, tmp_path / "x.ass")
    assert path.exists()
    back = read_subtitle(path)
    assert [c.text for c in back.cues] == ["こんにちは", "世界"]
    assert back.cues[0].start == pytest.approx(0.0, abs=0.01)
    assert back.cues[1].end == pytest.approx(3.0, abs=0.01)


def test_srt_written(tmp_path):
    sub = Subtitle(cues=[Cue(0.0, 1.0, "test")])
    path = write_srt(sub, tmp_path / "x.srt")
    content = path.read_text(encoding="utf-8")
    assert "test" in content and "-->" in content
