from .base import TTSEngine
from .voicevox import VoicevoxEngine
from .aivisspeech import AivisSpeechEngine

ENGINES = {
    "voicevox": VoicevoxEngine,
    "aivisspeech": AivisSpeechEngine,
}


def get_engine(name: str, **kwargs) -> TTSEngine:
    try:
        cls = ENGINES[name]
    except KeyError:
        raise ValueError(f"unknown engine: {name!r} (choose from {list(ENGINES)})")
    return cls(**kwargs)


__all__ = ["TTSEngine", "VoicevoxEngine", "AivisSpeechEngine", "get_engine", "ENGINES"]
