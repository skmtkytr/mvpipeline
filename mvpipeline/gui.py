"""簡易 web GUI (Gradio)。CLIと同じ pipeline.py を叩くだけの薄い層。

起動: mvp gui    (要 extras: gui)
ブラウザで系統A(テロップ生成)/系統B(字幕生成)をタブ切り替えで実行・プレビュー。
"""

from __future__ import annotations

from .pipeline import run_tts_telop, run_voice_subtitle
from .tts import ENGINES, get_engine


def _cue_rows(subtitle) -> list[list[str]]:
    return [[f"{c.start:.2f}", f"{c.end:.2f}", c.text] for c in subtitle.cues]


def parse_speakers(data: list[dict]) -> list[tuple[str, int]]:
    """/speakers レスポンス -> ドロップダウン用 (label, id) 列。純粋関数(テスト対象)。"""
    choices: list[tuple[str, int]] = []
    for sp in data:
        for st in sp.get("styles", []):
            choices.append((f"{sp.get('name')} / {st.get('name')} ({st.get('id')})", st.get("id")))
    return choices


def _speaker_choices(engine_name: str, base_url: str):
    import gradio as gr

    try:
        with get_engine(engine_name, base_url=base_url or None) as eng:
            data = eng.speakers()
    except Exception as e:  # エンジン未起動など
        return gr.update(choices=[], value=None), f"⚠ 話者取得失敗（エンジン起動中？）: {e}"

    choices = parse_speakers(data)
    value = choices[0][1] if choices else None
    return gr.update(choices=choices, value=value), f"✓ {len(choices)} styles"


def _gen_telop(script, engine_name, speaker, base_url, gap, background, split_sentences):
    import gradio as gr

    if not (script or "").strip():
        raise gr.Error("台本が空です")
    res = run_tts_telop(
        script.splitlines(),
        engine=engine_name,
        speaker=int(speaker) if speaker not in (None, "") else None,
        base_url=base_url or None,
        gap=float(gap),
        background=background or None,
        burn=True,
        split_sentences=bool(split_sentences),
    )
    return (
        str(res.audio),
        str(res.video) if res.video else None,
        str(res.ass),
        _cue_rows(res.subtitle),
    )


def _gen_subtitle(media, model, language, max_chars, pause_gap, burn):
    import gradio as gr

    if not media:
        raise gr.Error("メディアファイルを選択してください")
    res = run_voice_subtitle(
        media,
        model=model,
        language=language,
        max_chars=int(max_chars),
        pause_gap=float(pause_gap),
        burn=burn,
    )
    return (
        str(res.video) if res.video else None,
        str(res.ass),
        str(res.srt),
        _cue_rows(res.subtitle),
    )


def build_app():
    import gradio as gr

    engines = list(ENGINES)
    with gr.Blocks(title="mvpipeline") as app:
        gr.Markdown("# mvpipeline\nTTS同期テロップ(A) / 人声字幕(B) を生成する。")

        with gr.Tab("系統A: TTS同期テロップ"):
            with gr.Row():
                with gr.Column():
                    a_script = gr.Textbox(
                        label="台本（1行 = 1テロップ）", lines=8,
                        placeholder="こんにちは、ずんだもんなのだ。\n今日は…",
                    )
                    a_engine = gr.Dropdown(engines, value=engines[0], label="エンジン")
                    a_base = gr.Textbox(label="base URL（空でエンジン既定）", value="")
                    with gr.Row():
                        a_speaker = gr.Dropdown([], label="話者", interactive=True)
                        a_refresh = gr.Button("話者を取得", scale=0)
                    a_status = gr.Markdown("")
                    a_gap = gr.Slider(0.0, 2.0, value=0.3, step=0.05, label="クリップ間の無音(秒)")
                    a_split = gr.Checkbox(value=True, label="句点(。!?)で文分割してテロップ化")
                    a_bg = gr.File(label="背景動画/画像（任意）", type="filepath")
                    a_run = gr.Button("生成", variant="primary")
                with gr.Column():
                    a_audio = gr.Audio(label="音声", type="filepath")
                    a_video = gr.Video(label="動画")
                    a_ass = gr.File(label="telop.ass")
                    a_table = gr.Dataframe(
                        headers=["start", "end", "text"], label="テロップ", wrap=True
                    )

            a_refresh.click(_speaker_choices, [a_engine, a_base], [a_speaker, a_status])
            a_engine.change(_speaker_choices, [a_engine, a_base], [a_speaker, a_status])
            a_run.click(
                _gen_telop,
                [a_script, a_engine, a_speaker, a_base, a_gap, a_bg, a_split],
                [a_audio, a_video, a_ass, a_table],
            )

        with gr.Tab("系統B: 人声字幕"):
            with gr.Row():
                with gr.Column():
                    b_media = gr.File(label="動画/音声", type="filepath")
                    b_model = gr.Dropdown(
                        ["large-v3", "large-v2", "medium", "small"],
                        value="large-v3", label="Whisperモデル",
                    )
                    b_lang = gr.Textbox(label="言語コード", value="ja")
                    b_chars = gr.Slider(8, 40, value=22, step=1, label="1行の最大文字数(キャップ)")
                    b_pause = gr.Slider(
                        0.2, 1.5, value=0.5, step=0.05, label="改行する無音の長さ(秒)"
                    )
                    b_burn = gr.Checkbox(value=True, label="元動画へ焼き込む")
                    b_run = gr.Button("文字起こし＆字幕生成", variant="primary")
                with gr.Column():
                    b_video = gr.Video(label="焼き込み動画")
                    b_ass = gr.File(label="sub.ass")
                    b_srt = gr.File(label="sub.srt")
                    b_table = gr.Dataframe(
                        headers=["start", "end", "text"], label="字幕", wrap=True
                    )

            b_run.click(
                _gen_subtitle,
                [b_media, b_model, b_lang, b_chars, b_pause, b_burn],
                [b_video, b_ass, b_srt, b_table],
            )

    return app


def launch(host: str = "127.0.0.1", port: int = 7860, share: bool = False) -> None:
    build_app().launch(server_name=host, server_port=port, share=share)
