from mvpipeline.gui import _cue_rows, parse_speakers
from mvpipeline.subtitle.model import Cue, Subtitle


def test_parse_speakers_flattens_styles():
    data = [
        {"name": "ずんだもん", "styles": [{"name": "ノーマル", "id": 3}, {"name": "あまあま", "id": 1}]},
        {"name": "四国めたん", "styles": [{"name": "ノーマル", "id": 2}]},
    ]
    choices = parse_speakers(data)
    assert choices == [
        ("ずんだもん / ノーマル (3)", 3),
        ("ずんだもん / あまあま (1)", 1),
        ("四国めたん / ノーマル (2)", 2),
    ]


def test_parse_speakers_empty():
    assert parse_speakers([]) == []


def test_cue_rows_formats_times():
    sub = Subtitle(cues=[Cue(0.0, 1.234, "あ"), Cue(2.5, 3.0, "い")])
    assert _cue_rows(sub) == [["0.00", "1.23", "あ"], ["2.50", "3.00", "い"]]
