import json
from pathlib import Path

import pytest

from mvpipeline.timing.from_query import build_cues, query_duration

FIXTURE = Path(__file__).parent / "fixtures" / "audio_query.json"


@pytest.fixture
def query():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_query_duration_sums_all_components(query):
    # pre0.1 + post0.1 + (0.05+0.10)+(0+0.15)+pause0.30 + (0.05+0.10) = 0.95
    assert query_duration(query) == pytest.approx(0.95)


def test_query_duration_applies_speed_scale(query):
    query["speedScale"] = 2.0
    assert query_duration(query) == pytest.approx(0.475)


def test_query_duration_handles_null_lengths():
    q = {
        "accent_phrases": [
            {"moras": [{"consonant_length": None, "vowel_length": 0.2}], "pause_mora": None}
        ],
        "prePhonemeLength": 0.0,
        "postPhonemeLength": 0.0,
        "speedScale": 1.0,
    }
    assert query_duration(q) == pytest.approx(0.2)


def test_query_duration_empty():
    assert query_duration({}) == 0.0


def test_build_cues_accumulates_with_gap():
    cues = build_cues([("A", 1.0), ("B", 2.0), ("C", 0.5)], gap=0.3)
    expected = [(0.0, 1.0, "A"), (1.3, 3.3, "B"), (3.6, 4.1, "C")]
    for cue, (start, end, text) in zip(cues, expected):
        assert cue.start == pytest.approx(start)
        assert cue.end == pytest.approx(end)
        assert cue.text == text


def test_build_cues_zero_gap_is_contiguous():
    cues = build_cues([("A", 1.0), ("B", 1.0)], gap=0.0)
    assert cues[0].end == cues[1].start == 1.0


def test_build_cues_start_offset():
    cues = build_cues([("A", 1.0)], gap=0.0, start_offset=5.0)
    assert cues[0].start == 5.0 and cues[0].end == 6.0
