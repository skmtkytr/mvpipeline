"""mvp CLI: tts-telop (系統A)・voice-subtitle (系統B)・gui。実体は pipeline.py。"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer

app = typer.Typer(add_completion=False, help="Linux video pipeline (TTS telop / voice subtitle)")


@app.command("tts-telop")
def tts_telop(
    script: Path = typer.Argument(..., help="台本テキスト(1行=1テロップ)"),
    engine: str = typer.Option("aivisspeech", help="voicevox | aivisspeech"),
    speaker: Optional[int] = typer.Option(None, help="話者ID(未指定はエンジン既定)"),
    base_url: Optional[str] = typer.Option(None, help="エンジンのbase URL"),
    gap: float = typer.Option(0.3, help="クリップ間の無音(秒)"),
    outdir: Path = typer.Option(Path("out"), help="出力先"),
    background: Optional[Path] = typer.Option(None, help="背景動画/画像(未指定は単色)"),
    burn: bool = typer.Option(True, help="動画へ焼き込むか"),
) -> None:
    from .pipeline import run_tts_telop

    lines = script.read_text(encoding="utf-8").splitlines()
    res = run_tts_telop(
        lines,
        engine=engine,
        speaker=speaker,
        base_url=base_url,
        gap=gap,
        outdir=outdir,
        background=background,
        burn=burn,
    )
    typer.echo(f"audio: {res.audio}\nass:   {res.ass}")
    if res.video:
        typer.echo(f"video: {res.video}")


@app.command("voice-subtitle")
def voice_subtitle(
    media: Path = typer.Argument(..., help="人声の動画/音声"),
    model: str = typer.Option("large-v3", help="Whisperモデル"),
    language: str = typer.Option("ja", help="言語コード"),
    outdir: Path = typer.Option(Path("out"), help="出力先"),
    burn: bool = typer.Option(True, help="元動画へ焼き込むか"),
    max_chars: int = typer.Option(22, help="1行の最大文字数"),
) -> None:
    from .pipeline import run_voice_subtitle

    res = run_voice_subtitle(
        media, model=model, language=language, outdir=outdir, burn=burn, max_chars=max_chars
    )
    typer.echo(f"ass: {res.ass}  ({len(res.subtitle.cues)} cues)")
    if res.video:
        typer.echo(f"video: {res.video}")


@app.command("gui")
def gui(
    host: str = typer.Option("127.0.0.1", help="待受ホスト"),
    port: int = typer.Option(7860, help="ポート"),
    share: bool = typer.Option(False, help="Gradio共有リンクを作る"),
) -> None:
    """簡易 web GUI を起動(要 extras: gui)。"""
    from .gui import launch

    launch(host=host, port=port, share=share)


if __name__ == "__main__":
    app()
