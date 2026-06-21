from mvpipeline.text import split_units


def test_splits_at_period():
    assert split_units(["今日は晴れ。明日は雨。"]) == ["今日は晴れ。", "明日は雨。"]


def test_keeps_trailing_text_without_period():
    assert split_units(["これは途中"]) == ["これは途中"]


def test_newline_is_a_boundary():
    assert split_units(["一行目。", "二行目です"]) == ["一行目。", "二行目です"]


def test_question_and_exclamation_split():
    assert split_units(["元気？うん！そう。"]) == ["元気？", "うん！", "そう。"]


def test_comma_kept_by_default():
    assert split_units(["あれ、これ。"]) == ["あれ、これ。"]


def test_comma_split_when_enabled():
    assert split_units(["あれ、これ。"], split_comma=True) == ["あれ、", "これ。"]


def test_blank_and_whitespace_lines_dropped():
    assert split_units(["", "  ", "本文。"]) == ["本文。"]


def test_strips_surrounding_whitespace():
    assert split_units(["  先頭。 末尾。  "]) == ["先頭。", "末尾。"]
