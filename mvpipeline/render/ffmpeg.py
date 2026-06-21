"""ffmpeg/libass による焼き込み・mux。subprocess を薄く包む。"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


def _ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if not exe:
        raise RuntimeError("ffmpeg not found on PATH")
    return exe


def _run(args: list[str]) -> None:
    subprocess.run([_ffmpeg(), "-y", "-hide_banner", *args], check=True)


def _escape_ass_path(path: Path) -> str:
    # subtitles フィルタ内の特殊文字をエスケープ
    s = str(path)
    return s.replace("\\", "\\\\").replace(":", r"\:").replace("'", r"\'")


def render_telop(
    audio: str | Path,
    ass: str | Path,
    out: str | Path,
    background: str | Path | None = None,
    width: int = 1920,
    height: int = 1080,
    fps: int = 30,
    bg_color: str = "black",
) -> Path:
    """系統A: 音声 + ASS を背景に焼いて動画化。background未指定なら単色背景を生成。"""
    audio, ass, out = Path(audio), Path(ass), Path(out)
    sub = f"subtitles='{_escape_ass_path(ass)}'"

    if background is not None:
        args = [
            "-i", str(background),
            "-i", str(audio),
            "-vf", sub,
            "-map", "0:v", "-map", "1:a",
            "-c:v", "libx264", "-c:a", "aac",
            "-shortest", str(out),
        ]
    else:
        args = [
            "-f", "lavfi", "-i", f"color=c={bg_color}:s={width}x{height}:r={fps}",
            "-i", str(audio),
            "-vf", sub,
            "-c:v", "libx264", "-c:a", "aac",
            "-shortest", str(out),
        ]
    _run(args)
    return out


def burn_subtitle(video: str | Path, ass: str | Path, out: str | Path) -> Path:
    """系統B: 既存動画に ASS を焼き込む(音声はそのままコピー)。"""
    video, ass, out = Path(video), Path(ass), Path(out)
    _run(
        [
            "-i", str(video),
            "-vf", f"subtitles='{_escape_ass_path(ass)}'",
            "-c:a", "copy",
            str(out),
        ]
    )
    return out


def extract_audio(media: str | Path, out_wav: str | Path, sr: int = 16000) -> Path:
    """ASR入力用に 16k mono wav を抽出。"""
    media, out_wav = Path(media), Path(out_wav)
    _run(["-i", str(media), "-vn", "-ac", "1", "-ar", str(sr), str(out_wav)])
    return out_wav
