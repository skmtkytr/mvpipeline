"""Hugging Face キャッシュの書き込み先を保証する。

既定の ~/.cache/huggingface/hub が他ユーザ(root等)所有で書けない環境があるため、
HF_HOME / HF_HUB_CACHE が未設定 かつ 既定が書けない場合に限り、ユーザ所有の場所へ退避する。
huggingface_hub が import される前(=gradio/whisperx import 前)に呼ぶこと。
"""

from __future__ import annotations

import os
from pathlib import Path


def ensure_hf_cache(fallback: Path | None = None) -> str | None:
    """必要なら HF_HOME を書き込み可能な場所へ設定。設定したらそのパスを返す(不要なら None)。"""
    if os.environ.get("HF_HOME") or os.environ.get("HF_HUB_CACHE"):
        return None  # ユーザが明示指定済みなら尊重

    hub = Path.home() / ".cache" / "huggingface" / "hub"
    # 存在する最も近い親で書込可否を判定(未作成なら親に作れるかで決まる)。
    probe = hub
    while not probe.exists():
        probe = probe.parent
    if os.access(probe, os.W_OK):
        return None  # 既定の場所に作れる/書けるなら何もしない

    fallback = fallback or (Path.home() / ".cache" / "mvpipeline-hf")
    fallback.mkdir(parents=True, exist_ok=True)
    os.environ["HF_HOME"] = str(fallback)
    return str(fallback)
