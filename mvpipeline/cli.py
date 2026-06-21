"""mvp CLI: tts-telop (系統A)・voice-subtitle (系統B)・gui。実体は pipeline.py。"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer

from .hfcache import ensure_hf_cache

# gradio/whisperx(=huggingface_hub) を import する前に HF キャッシュ先を確定させる。
# 既定が root 所有等で書けない場合のみ書ける場所へ退避する。
_HF_FALLBACK = ensure_hf_cache()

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
    split_sentences: bool = typer.Option(True, help="句点(。!?)で文分割してテロップ化"),
    split_comma: bool = typer.Option(False, help="読点(、)でも分割する"),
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
        split_sentences=split_sentences,
        split_comma=split_comma,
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
    max_chars: int = typer.Option(22, help="1行の最大文字数(キャップ)"),
    pause_gap: float = typer.Option(0.5, help="この秒数を超える無音で改行(文境界の近似)"),
) -> None:
    if _HF_FALLBACK:
        typer.echo(f"[hfcache] HF_HOME -> {_HF_FALLBACK} (既定が書込不可のため退避)", err=True)
    from .pipeline import run_voice_subtitle

    res = run_voice_subtitle(
        media,
        model=model,
        language=language,
        outdir=outdir,
        burn=burn,
        max_chars=max_chars,
        pause_gap=pause_gap,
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
    if _HF_FALLBACK:
        typer.echo(f"[hfcache] HF_HOME -> {_HF_FALLBACK} (既定が書込不可のため退避)", err=True)
    from .gui import launch

    launch(host=host, port=port, share=share)


if __name__ == "__main__":
    app()
