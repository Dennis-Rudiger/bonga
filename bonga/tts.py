import os
import wave
import pathlib
from dataclasses import dataclass
from typing import Optional, Protocol, runtime_checkable, cast

try:
    from dotenv import load_dotenv  # type: ignore
except Exception:  # optional dependency during static checks
    def load_dotenv(*args, **kwargs):  # type: ignore
        return False

@runtime_checkable
class PiperVoiceType(Protocol):
    def synthesize_wav(self, text: str, wav_file, syn_config=None) -> None: ...

try:
    from piper import PiperVoice  # type: ignore
except Exception:
    PiperVoice = None  # type: ignore

load_dotenv()

DEFAULT_VOICE_KEY = os.getenv("BONGA_PIPER_VOICE_KEY", "sw_CD-lanfrica-medium")
ROOT_DIR = pathlib.Path(__file__).resolve().parents[1]
VOICE_DIR = ROOT_DIR / "models" / "piper"


@dataclass
class TTSConfig:
    voice_key: str = DEFAULT_VOICE_KEY  # e.g., sw_CD-lanfrica-medium
    use_cuda: bool = False  # set True if onnxruntime-gpu installed
    volume: float = 1.0
    length_scale: float = 1.0
    noise_scale: float = 0.667
    noise_w_scale: float = 0.8
    normalize_audio: bool = True


class TTS:
    """
    Simple Piper-based TTS for Swahili using the sw_CD-lanfrica-medium voice.
    """

    def __init__(self, config: Optional[TTSConfig] = None):
        self.config = config or TTSConfig()
        self._voice: Optional[PiperVoiceType] = None

    def _voice_paths(self):
        onnx = VOICE_DIR / f"{self.config.voice_key}.onnx"
        cfg = VOICE_DIR / f"{self.config.voice_key}.onnx.json"
        return onnx, cfg

    def _ensure_voice(self):
        if self._voice is None:
            onnx_path, _ = self._voice_paths()
            if not onnx_path.exists():
                raise FileNotFoundError(
                    f"Piper voice not found: {onnx_path}. Run scripts/download_models.py"
                )
            if PiperVoice is None:
                raise ImportError("piper-tts is not installed. Run: pip install piper-tts")
            loaded = PiperVoice.load(str(onnx_path), use_cuda=self.config.use_cuda)  # type: ignore[attr-defined]
            # At runtime, loaded has synthesize_wav; cast to satisfy static analysis
            self._voice = cast(PiperVoiceType, loaded)

    def synthesize_to_wav(self, text: str, out_wav: str):
        from piper import SynthesisConfig  # type: ignore

        self._ensure_voice()
        pathlib.Path(out_wav).parent.mkdir(parents=True, exist_ok=True)
        syn_cfg = SynthesisConfig(
            volume=self.config.volume,
            length_scale=self.config.length_scale,
            noise_scale=self.config.noise_scale,
            noise_w_scale=self.config.noise_w_scale,
            normalize_audio=self.config.normalize_audio,
        )
        voice = self._voice
        if voice is None:
            raise RuntimeError("Piper voice not loaded")
        with wave.open(out_wav, "wb") as wf:
            voice.synthesize_wav(text, wf, syn_config=syn_cfg)
