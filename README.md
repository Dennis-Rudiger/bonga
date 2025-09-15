# Bonga: Swahili/Sheng TTS and STT (Offline)

This repo provides a simple, local-first toolkit for:

- TTS (text to speech) in Swahili via Piper using the sw_CD-lanfrica-medium voice.
- STT (speech to text) for Swahili/Sheng using Faster-Whisper multilingual models.

It targets Windows and works on CPU by default. GPU is optional if you have CUDA 12 + cuDNN 9 installed.

## Quick start (Windows PowerShell)

1) Create a virtual environment and install deps

```
python -m venv .venv
. .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2) Download the Swahili Piper voice

```
python scripts/download_models.py
```

3) Run TTS (Swahili)

```
python -m bonga.cli tts --text "Hujambo! Karibu kwenye mradi wa Bonga." --out out\tts.wav
```

4) Run STT on an audio file (automatic language detect; you can force `--lang sw`)

```
python -m bonga.cli stt --audio path\to\audio.wav --lang sw
```

Output will be printed to the console and saved to `out/stt.txt` unless you override it.

## Web UI (Gradio)

You can run a simple local web app to try TTS and STT in your browser:

```
python app.py
```

This starts a local server and opens your browser. The TTS tab lets you type text and get audio; the STT tab lets you record/upload audio and get a transcript.

## Notes on Sheng

There is no dedicated Sheng ASR model yet. Faster-Whisper is multilingual and typically handles Swahili/English code-switching reasonably well. You can try:

- `--lang sw` to bias towards Swahili
- omit `--lang` to auto-detect

## GPU (optional)

If you have an NVIDIA GPU with CUDA 12 + cuDNN 9, set:

```
$env:BONGA_DEVICE="cuda"; $env:BONGA_COMPUTE_TYPE="float16"
```

And install `onnxruntime-gpu` if you want to accelerate Piper:

```
pip install onnxruntime-gpu
```

Read more:
- Faster-Whisper GPU requirements (CUDA 12 + cuDNN 9): https://pypi.org/project/faster-whisper/
- Piper Python API: https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/API_PYTHON.md
- Swahili Piper voice key: `sw_CD-lanfrica-medium` from https://huggingface.co/rhasspy/piper-voices

## Project layout

- `bonga/` Python package with simple TTS and STT helpers and a CLI
- `scripts/download_models.py` one-shot downloader for Piper voice
- `models/` downloaded models (Piper)
- `out/` generated audio/text

## Troubleshooting

- On first STT run, Faster-Whisper will download the model weights to your HF cache. If your network blocks this, pre-download models using the HF Hub or run once while online.
- For Piper, ensure the `.onnx` and its `.onnx.json` live in the same folder (the downloader handles this).
- If you see GPU errors with Faster-Whisper, switch to CPU by unsetting env vars or setting `BONGA_DEVICE=cpu`.

## License

Code here is MIT. Piper models have their own licenses; check the model card.
