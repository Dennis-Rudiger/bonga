import argparse
import os
import pathlib
try:
    from dotenv import load_dotenv  # type: ignore
except Exception:
    def load_dotenv(*args, **kwargs):  # type: ignore
        return False

from .stt import STT, STTConfig
from .tts import TTS, TTSConfig

load_dotenv()


def _cmd_tts(args):
    use_cuda = os.getenv("BONGA_DEVICE", "cpu").lower() == "cuda"
    tts = TTS(TTSConfig(voice_key=args.voice, use_cuda=use_cuda))
    out = args.out or str(pathlib.Path("out") / "tts.wav")
    tts.synthesize_to_wav(args.text, out)
    print(f"Saved: {out}")


def _cmd_stt(args):
    cfg = STTConfig(
        model_size=args.model,
        device=os.getenv("BONGA_DEVICE", "cpu"),
        compute_type=os.getenv("BONGA_COMPUTE_TYPE", "int8"),
        language=args.lang,
        beam_size=args.beam_size,
        vad_filter=not args.no_vad,
        word_timestamps=args.word_timestamps,
    )
    stt = STT(cfg)
    text = stt.transcribe(args.audio, args.out)
    print(text)
    if args.out:
        print(f"Saved transcript: {args.out}")


def main():
    p = argparse.ArgumentParser(description="Bonga CLI: Swahili/Sheng TTS & STT")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_tts = sub.add_parser("tts", help="Synthesize Swahili text to speech with Piper")
    p_tts.add_argument("--text", required=True, help="Text in Swahili/Sheng")
    p_tts.add_argument("--voice", default=os.getenv("BONGA_PIPER_VOICE_KEY", "sw_CD-lanfrica-medium"))
    p_tts.add_argument("--out", help="Output WAV path (default out/tts.wav)")
    p_tts.set_defaults(func=_cmd_tts)

    p_stt = sub.add_parser("stt", help="Transcribe audio to text with Faster-Whisper")
    p_stt.add_argument("--audio", required=True, help="Path to audio file (wav/mp3/flac...) ")
    p_stt.add_argument("--lang", help="Override language code (e.g., sw). If omitted, auto-detect.")
    p_stt.add_argument("--model", default=os.getenv("BONGA_WHISPER_MODEL", "small"), help="Model size or HF model name")
    p_stt.add_argument("--beam-size", type=int, default=5)
    p_stt.add_argument("--no-vad", action="store_true", help="Disable VAD filter")
    p_stt.add_argument("--word-timestamps", action="store_true")
    p_stt.add_argument("--out", help="Save transcript to this file (default out/stt.txt)")
    p_stt.set_defaults(func=_cmd_stt)

    args = p.parse_args()
    if args.cmd == "stt" and not args.out:
        args.out = str(pathlib.Path("out") / "stt.txt")
    args.func(args)


if __name__ == "__main__":
    main()
