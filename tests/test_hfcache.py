import os

from mvpipeline.hfcache import ensure_hf_cache


def test_respects_existing_hf_home(monkeypatch, tmp_path):
    monkeypatch.setenv("HF_HOME", str(tmp_path / "x"))
    assert ensure_hf_cache() is None  # 明示指定は尊重(変更しない)


def test_respects_existing_hf_hub_cache(monkeypatch, tmp_path):
    monkeypatch.delenv("HF_HOME", raising=False)
    monkeypatch.setenv("HF_HUB_CACHE", str(tmp_path / "y"))
    assert ensure_hf_cache() is None


def test_noop_when_default_writable(monkeypatch, tmp_path):
    monkeypatch.delenv("HF_HOME", raising=False)
    monkeypatch.delenv("HF_HUB_CACHE", raising=False)
    # HOME を書ける tmp にすれば既定 hub も書けるので退避不要
    monkeypatch.setattr("pathlib.Path.home", lambda: tmp_path)
    assert ensure_hf_cache() is None
    assert "HF_HOME" not in os.environ


def test_falls_back_when_default_unwritable(monkeypatch, tmp_path):
    monkeypatch.delenv("HF_HOME", raising=False)
    monkeypatch.delenv("HF_HUB_CACHE", raising=False)
    monkeypatch.setattr("pathlib.Path.home", lambda: tmp_path)

    # 既定 hub を作って書込不可にする
    hub = tmp_path / ".cache" / "huggingface" / "hub"
    hub.mkdir(parents=True)
    orig_access = os.access
    monkeypatch.setattr(os, "access", lambda p, m: False if str(p) == str(hub) else orig_access(p, m))

    fb = tmp_path / "fallback"
    result = ensure_hf_cache(fallback=fb)
    assert result == str(fb)
    assert os.environ["HF_HOME"] == str(fb)
    assert fb.exists()
