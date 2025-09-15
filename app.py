import os
import pathlib
import tempfile
import uuid
import gradio as gr

from bonga.tts import TTS, TTSConfig
from bonga.stt import STT, STTConfig


ROOT = pathlib.Path(__file__).resolve().parent
OUT_DIR = ROOT / "out"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Best-effort cleanup of old generated wavs to avoid accumulation
for p in list(OUT_DIR.glob("tts_*.wav"))[:50]:
    try:
        p.unlink(missing_ok=True)
    except Exception:
        pass


# Reusable singletons
_tts = None
_stt = None


def get_tts(voice: str, use_cuda: bool):
    global _tts
    if _tts is None or _tts.config.voice_key != voice or _tts.config.use_cuda != use_cuda:
        _tts = TTS(TTSConfig(voice_key=voice, use_cuda=use_cuda))
    return _tts


def get_stt(model_size: str, device: str, compute_type: str, language: str | None):
    global _stt
    cfg = STTConfig(
        model_size=model_size,
        device=device,
        compute_type=compute_type,
        language=language or None,
    )
    # recreate if different config
    if _stt is None or _stt.config != cfg:
        _stt = STT(cfg)
    return _stt


def ui_tts(text: str, voice_key: str, use_cuda: bool, volume: float, length_scale: float,
           noise_scale: float, noise_w_scale: float, normalize_audio: bool):
    if not text or not text.strip():
        return None
    tts = get_tts(voice_key, use_cuda)
    # Use a temp wav and return its path for gradio to play/download
    # Use a unique filename per synthesis to avoid concurrent read/write races that can
    # trigger Content-Length mismatches in the ASGI stack.
    out_wav = OUT_DIR / f"tts_{uuid.uuid4().hex}.wav"
    # update run-time params by constructing a new TTS with same voice/cuda but adjusted gains
    tts.config.volume = volume
    tts.config.length_scale = length_scale
    tts.config.noise_scale = noise_scale
    tts.config.noise_w_scale = noise_w_scale
    tts.config.normalize_audio = normalize_audio
    tts.synthesize_to_wav(text, str(out_wav))
    # Read back as numpy to return directly, avoiding static file serving
    import soundfile as sf  # lazy import
    data, sr = sf.read(str(out_wav), dtype="float32")
    return (sr, data)


def ui_stt(audio_input, model_size: str, device: str, compute_type: str, language: str | None):
    if audio_input is None:
        return ""
    # audio_input can be a filepath or (sr, np.ndarray)
    # Simplest path: if it's a tuple, write to temp wav; if it's a filepath, pass through
    if isinstance(audio_input, tuple):
        # Write temporary wav
        import soundfile as sf
        sr, data = audio_input
        tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        tmp.close()
        sf.write(tmp.name, data, sr)
        audio_path = tmp.name
    else:
        audio_path = audio_input

    stt = get_stt(model_size, device, compute_type, language or None)
    out_txt = OUT_DIR / "stt.txt"
    text = stt.transcribe(audio_path, str(out_txt))
    return text


def build_app():
    default_voice = os.getenv("BONGA_PIPER_VOICE_KEY", "sw_CD-lanfrica-medium")
    default_model = os.getenv("BONGA_WHISPER_MODEL", "small")
    default_device = os.getenv("BONGA_DEVICE", "cpu")
    default_compute = os.getenv("BONGA_COMPUTE_TYPE", "int8")

    with gr.Blocks(title="Bonga: Swahili/Sheng TTS & STT") as demo:
        gr.Markdown("# Bonga: Swahili/Sheng TTS & STT")
        with gr.Tab("TTS"):
            txt = gr.Textbox(label="Text (Swahili/Sheng)", lines=3)
            with gr.Row():
                voice = gr.Textbox(value=default_voice, label="Piper Voice Key")
                cuda = gr.Checkbox(value=(default_device == "cuda"), label="Use CUDA (Piper)")
            with gr.Accordion("Advanced", open=False):
                volume = gr.Slider(0.1, 2.0, value=1.0, step=0.05, label="Volume")
                length_scale = gr.Slider(0.5, 2.0, value=1.0, step=0.05, label="Speed (length_scale)")
                noise_scale = gr.Slider(0.1, 1.5, value=0.667, step=0.01, label="Noise scale")
                noise_w_scale = gr.Slider(0.1, 1.5, value=0.8, step=0.01, label="Noise w scale")
                normalize_audio = gr.Checkbox(value=True, label="Normalize audio")
            out_audio = gr.Audio(label="Output", type="numpy")
            run_tts = gr.Button("Synthesize")
            run_tts.click(
                ui_tts,
                inputs=[txt, voice, cuda, volume, length_scale, noise_scale, noise_w_scale, normalize_audio],
                outputs=[out_audio],
            )

        with gr.Tab("STT"):
            mic = gr.Audio(sources=["microphone", "upload"], type="filepath", label="Record or upload")
            with gr.Row():
                model = gr.Textbox(value=default_model, label="Whisper model size/name")
                device = gr.Dropdown(["cpu", "cuda"], value=default_device, label="Device")
                compute = gr.Dropdown(["int8", "float16", "int8_float16", "default"], value=default_compute, label="Compute type")
                lang = gr.Textbox(value="sw", label="Language (optional, e.g., sw)")
            out_text = gr.Textbox(label="Transcript", lines=6)
            run_stt = gr.Button("Transcribe")
            run_stt.click(ui_stt, inputs=[mic, model, device, compute, lang], outputs=[out_text])

        gr.Markdown("Made for Swahili/Sheng. Piper for TTS, Faster-Whisper for STT.")

    # Serialize queue to reduce concurrency-related response size mismatches
    demo.queue(concurrency_count=1)
    return demo


if __name__ == "__main__":
    app = build_app()
    app.launch()
