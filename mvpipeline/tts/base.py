"""TTSEngine 抽象。VOICEVOX/AivisSpeech は同形APIなので差分は接続先と既定speakerのみ。

API契約 (両エンジン共通):
  POST /audio_query?text=...&speaker=ID        -> AudioQuery(JSON)
  POST /synthesis?speaker=ID  (body: AudioQuery) -> wav(bytes)
"""

from __future__ import annotations

from abc import ABC

import httpx


class TTSEngine(ABC):
    #: サブクラスが上書き
    default_base_url: str = ""
    default_speaker: int = 0

    def __init__(
        self,
        base_url: str | None = None,
        speaker: int | None = None,
        timeout: float = 60.0,
    ) -> None:
        self.base_url = (base_url or self.default_base_url).rstrip("/")
        self.speaker = self.default_speaker if speaker is None else speaker
        self._client = httpx.Client(base_url=self.base_url, timeout=timeout)

    def speakers(self) -> list[dict]:
        """話者一覧。GUIのドロップダウン用。VOICEVOX/AivisSpeech共通の /speakers。"""
        r = self._client.get("/speakers")
        r.raise_for_status()
        return r.json()

    def audio_query(self, text: str, speaker: int | None = None) -> dict:
        r = self._client.post(
            "/audio_query",
            params={"text": text, "speaker": self._spk(speaker)},
        )
        r.raise_for_status()
        return r.json()

    def synthesis(self, query: dict, speaker: int | None = None) -> bytes:
        r = self._client.post(
            "/synthesis",
            params={"speaker": self._spk(speaker)},
            json=query,
        )
        r.raise_for_status()
        return r.content

    def speak(self, text: str, speaker: int | None = None) -> tuple[bytes, dict]:
        """text -> (wav_bytes, audio_query)。queryは尺計算に使う。"""
        query = self.audio_query(text, speaker)
        wav = self.synthesis(query, speaker)
        return wav, query

    def _spk(self, speaker: int | None) -> int:
        return self.speaker if speaker is None else speaker

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> "TTSEngine":
        return self

    def __exit__(self, *exc) -> None:
        self.close()
