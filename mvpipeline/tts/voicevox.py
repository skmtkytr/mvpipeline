from __future__ import annotations

from .base import TTSEngine


class VoicevoxEngine(TTSEngine):
    default_base_url = "http://127.0.0.1:50021"
    default_speaker = 3  # ずんだもん(ノーマル)
