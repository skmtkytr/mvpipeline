from __future__ import annotations

from .base import TTSEngine


class AivisSpeechEngine(TTSEngine):
    # VOICEVOX互換API。既定ポートが異なる。
    default_base_url = "http://127.0.0.1:10101"
    default_speaker = 888753760  # Anneli(ノーマル) 既定話者
