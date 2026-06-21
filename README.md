# mvpipeline

Linux 向け動画編集自動化。2系統:

- **系統A (tts-telop)**: 合成音声(VOICEVOX / AivisSpeech)と**同期するテロップ**を自動生成
- **系統B (voice-subtitle)**: 人間の声から WhisperX で**字幕**を自動生成

両系統は共通の中間表現 `Cue(start, end, text)` に落ち、ASS/SRT 出力・ffmpeg 焼き込みを共有する。

## 設計の要点

- **系統Aはアライメント不要**: 台本を句点(。!?)で文分割し「1文 = 1音声クリップ = 1テロップ」。
  各クリップの尺は合成済み wav の実測長を使うので、字幕と音声は ASS の解像度(10ms)まで一致する。
- **系統Bは forced alignment + ポーズ分割**: WhisperX が word 単位 timestamp を返す。
  ただし WhisperX の整列は word 間にギャップを作らず、無音は直前トークンの尺に吸収される。
  そこで「**語尺が閾値(既定0.5s)以上の箇所で改行**」をポーズ検出の主信号にし、文字数/尺をキャップにする。
  ASR が句読点を出す場合は文末記号でも改行する(句読点復元モデルは未使用 — 安全性と口語精度の理由)。
- **両TTSエンジン対応**: VOICEVOX/AivisSpeech は同形API。差分は接続先と既定話者のみ(`mvpipeline/tts/`)。
- ASR(torch/whisperx)は重いので任意 extras。CUDA(RTX4090)で float16 実行。

```
台本.txt ─▶ TTSエンジン ─▶ 音声 + 実測尺 ──┐
人声.mp4 ─▶ WhisperX  ─▶ word timestamp ──┴─▶ Cue列 ─▶ ASS/SRT ─▶ ffmpeg ─▶ 動画
```

## セットアップ

```fish
uv venv --python 3.12 .venv
uv pip install --python .venv -e ".[dev]"          # 系統A + テスト
uv pip install --python .venv -e ".[dev,asr]"      # 系統B(torch/whisperx)
uv pip install --python .venv -e ".[dev,asr,gui]"  # GUIも入れる

docker compose up -d voicevox      # or: aivisspeech
```

> 系統B のモデルは Hugging Face からDLされる。`~/.cache/huggingface/hub` が
> 他ユーザ(root等)所有で書けない場合は `export HF_HOME=$HOME/.cache/mvpipeline-hf`
> のように書き込める場所を指定する。

## 使い方

```fish
# 系統A: 台本(1行=1テロップ) -> out/voice.wav, telop.ass/srt, final.mp4
.venv/bin/mvp tts-telop script.txt --engine voicevox --speaker 3

# 系統B: 人声動画 -> out/sub.ass/srt, final.mp4(元動画に焼き込み)
.venv/bin/mvp voice-subtitle interview.mp4 --model large-v3 --language ja

# 簡易GUI(ブラウザ): タブで系統A/Bを実行・プレビュー・ダウンロード
.venv/bin/mvp gui          # http://127.0.0.1:7860
```

## テスト

```fish
.venv/bin/python -m pytest -q
```

ネットワーク/GPU/エンジン不要のユニットテスト(尺計算・字幕分割・wav連結・ASS往復)で
同期ロジックを検証している。

## 構成

| パス | 役割 |
|---|---|
| `mvpipeline/tts/` | TTSEngine 抽象 + voicevox/aivisspeech 実装 |
| `mvpipeline/timing/from_query.py` | 系統A: 尺 -> Cue 列 |
| `mvpipeline/text.py` | 系統A: 台本を句点で文(テロップ単位)分割 |
| `mvpipeline/timing/from_asr.py` | 系統B: word timestamp -> Cue 列(ポーズ分割) |
| `mvpipeline/asr.py` | 系統B: WhisperX ラッパ(遅延import) |
| `mvpipeline/audio.py` | wav 連結・無音挿入・実測尺(標準ライブラリのみ) |
| `mvpipeline/subtitle/` | Cue モデル + ASS/SRT 入出力(pysubs2) |
| `mvpipeline/render/ffmpeg.py` | libass 焼き込み・mux・音声抽出 |
| `mvpipeline/hfcache.py` | HF キャッシュ先の自動退避(既定が書込不可な環境向け) |
| `mvpipeline/pipeline.py` | 系統A/B のオーケストレーション(CLI/GUI共有の入口) |
| `mvpipeline/cli.py` | `mvp tts-telop` / `mvp voice-subtitle` / `mvp gui` |
| `mvpipeline/gui.py` | Gradio 簡易 web GUI(pipeline.py を叩く薄い層) |
