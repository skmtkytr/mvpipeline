"""系統A/B のオーケストレーション。CLI と GUI が共有する単一の入口。"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .subtitle.model import Subtitle


@dataclass
class TelopResult:
    audio: Path
    ass: Path
    srt: Path
    subtitle: Subtitle
    video: Path | None = None


@dataclass
class SubtitleResult:
    ass: Path
    srt: Path
    subtitle: Subtitle
    video: Path | None = None


def run_tts_telop(
    lines: list[str],
    engine: str = "aivisspeech",
    speaker: int | None = None,
    base_url: str | None = None,
    gap: float = 0.3,
    outdir: str | Path = "out",
    background: str | Path | None = None,
    burn: bool = True,
    split_sentences: bool = True,
    split_comma: bool = False,
) -> TelopResult:
    """系統A: 台本行 -> 音声 + テロップ + (任意で)動画。

    split_sentences=True で各行を句点(。!?)で文分割し、句読点位置でテロップを割る。
    """
    from .audio import concat_wavs, wav_duration
    from .render.ffmpeg import render_telop
    from .subtitle.ass import write_ass, write_srt
    from .text import split_units
    from .timing.from_query import build_subtitle
    from .tts import get_engine

    if split_sentences:
        lines = split_units(lines, split_comma=split_comma)
    else:
        lines = [ln.strip() for ln in lines if ln.strip()]
    if not lines:
        raise ValueError("script is empty")

    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    eng = get_engine(engine, base_url=base_url, speaker=speaker)
    clips: list[bytes] = []
    items: list[tuple[str, float]] = []
    with eng:
        for line in lines:
            wav, _query = eng.speak(line)
            clips.append(wav)
            # 推定でなく合成済みwavの実測尺で字幕と音声を厳密一致させる
            items.append((line, wav_duration(wav)))

    audio_path = outdir / "voice.wav"
    concat_wavs(clips, gap=gap, out_path=audio_path)

    sub = build_subtitle(items, gap=gap)
    ass_path = write_ass(sub, outdir / "telop.ass")
    srt_path = write_srt(sub, outdir / "telop.srt")

    video_path = None
    if burn:
        video_path = render_telop(audio_path, ass_path, outdir / "final.mp4", background=background)

    return TelopResult(audio=audio_path, ass=ass_path, srt=srt_path, subtitle=sub, video=video_path)


def run_voice_subtitle(
    media: str | Path,
    model: str = "large-v3",
    language: str = "ja",
    outdir: str | Path = "out",
    burn: bool = True,
    max_chars: int = 22,
    pause_gap: float = 0.5,
) -> SubtitleResult:
    """系統B: 人声メディア -> 字幕 + (動画なら)焼き込み。

    pause_gap: word間の無音がこの秒数を超えたら改行(文境界の近似)。
    """
    from .asr import transcribe_words
    from .render.ffmpeg import burn_subtitle, extract_audio
    from .subtitle.ass import write_ass, write_srt
    from .timing.from_asr import words_to_cues

    media = Path(media)
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    wav = extract_audio(media, outdir / "asr_input.wav")
    words = transcribe_words(wav, model=model, language=language)

    # 一つの「ポーズ」つまみで、ギャップ検出と尺吸収検出の両方を駆動する
    sub = Subtitle(
        cues=words_to_cues(words, max_chars=max_chars, max_gap=pause_gap, pause_dur=pause_gap)
    )
    ass_path = write_ass(sub, outdir / "sub.ass")
    srt_path = write_srt(sub, outdir / "sub.srt")

    video_path = None
    if burn and media.suffix.lower() in {".mp4", ".mkv", ".mov", ".webm"}:
        video_path = burn_subtitle(media, ass_path, outdir / "final.mp4")

    return SubtitleResult(ass=ass_path, srt=srt_path, subtitle=sub, video=video_path)
