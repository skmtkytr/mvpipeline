"""系統B: WhisperX による文字起こし + word単位アライメント。

torch/whisperx は重いので遅延 import。CUDA(RTX4090)で float16 実行を既定にする。
返り値は from_asr.words_to_cues がそのまま食える word dict 列。
"""

from __future__ import annotations

from pathlib import Path


def transcribe_words(
    audio: str | Path,
    model: str = "large-v3",
    language: str = "ja",
    device: str = "cuda",
    compute_type: str = "float16",
    batch_size: int = 16,
) -> list[dict]:
    import whisperx  # 遅延 import: extras [asr] 未導入でも他機能は動く

    audio_path = str(audio)
    asr_model = whisperx.load_model(model, device, compute_type=compute_type, language=language)
    audio_data = whisperx.load_audio(audio_path)
    result = asr_model.transcribe(audio_data, batch_size=batch_size, language=language)

    align_model, meta = whisperx.load_align_model(language_code=language, device=device)
    aligned = whisperx.align(
        result["segments"], align_model, meta, audio_data, device, return_char_alignments=False
    )

    # WhisperX の align 出力は word から句読点を落とすため、文末ブレークが効かない。
    # 代わりに segment(≒文/句)境界を seg_end で印付けし、字幕の強制改行点にする。
    words: list[dict] = []
    for seg in aligned.get("segments", []):
        seg_words = seg.get("words", [])
        for i, w in enumerate(seg_words):
            words.append(
                {
                    "word": w.get("word", ""),
                    "start": w.get("start"),
                    "end": w.get("end"),
                    "seg_end": i == len(seg_words) - 1,
                }
            )
    return words
