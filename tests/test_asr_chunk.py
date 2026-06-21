import pytest

from mvpipeline.timing.from_asr import words_to_cues


def w(word, start, end):
    return {"word": word, "start": start, "end": end}


def test_sentence_end_forces_break():
    words = [w("これは", 0.0, 0.5), w("テスト。", 0.5, 1.0), w("次の文", 1.1, 1.6)]
    cues = words_to_cues(words, max_chars=100)
    assert len(cues) == 2
    assert cues[0].text == "これはテスト。"
    assert cues[0].end == pytest.approx(1.0)
    assert cues[1].text == "次の文"


def test_max_chars_break():
    words = [w("あ", i * 0.1, i * 0.1 + 0.1) for i in range(10)]
    cues = words_to_cues(words, max_chars=4, max_dur=100)
    assert all(len(c.text) <= 4 for c in cues)
    assert "".join(c.text for c in cues) == "あ" * 10


def test_gap_break():
    words = [w("前", 0.0, 0.5), w("後", 3.0, 3.5)]  # 2.5s gap
    cues = words_to_cues(words, max_gap=0.8, max_chars=100)
    assert len(cues) == 2


def test_skips_words_without_timestamps():
    words = [w("有効", 0.0, 0.5), {"word": "無効", "start": None, "end": None}]
    cues = words_to_cues(words, max_chars=100)
    assert len(cues) == 1
    assert cues[0].text == "有効"


def test_seg_end_forces_break_without_punctuation():
    # WhisperX は句読点を落とすので seg_end で文境界を切る
    words = [
        {"word": "天気ですね", "start": 0.0, "end": 0.5, "seg_end": True},
        {"word": "公園を", "start": 0.6, "end": 1.0, "seg_end": False},
    ]
    cues = words_to_cues(words, max_chars=100, max_gap=100)
    assert len(cues) == 2
    assert cues[0].text == "天気ですね"
    assert cues[1].text == "公園を"


def test_empty_returns_no_cues():
    assert words_to_cues([]) == []


def test_max_duration_break():
    words = [w(str(i), i * 1.0, i * 1.0 + 1.0) for i in range(10)]
    cues = words_to_cues(words, max_chars=100, max_dur=3.0, max_gap=100)
    assert all(c.duration <= 4.0 for c in cues)
    assert len(cues) > 1
