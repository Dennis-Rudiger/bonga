import os
import pathlib
from dataclasses import dataclass
from typing import Optional

try:
    from dotenv import load_dotenv  # type: ignore
except Exception:  # optional dependency during static checks
    def load_dotenv(*args, **kwargs):  # type: ignore
        return False

load_dotenv()

DEFAULT_DEVICE = os.getenv("BONGA_DEVICE", "cpu")
DEFAULT_COMPUTE_TYPE = os.getenv("BONGA_COMPUTE_TYPE", "int8")
DEFAULT_MODEL = os.getenv("BONGA_WHISPER_MODEL", "small")


@dataclass
class STTConfig:
    model_size: str = DEFAULT_MODEL
    device: str = DEFAULT_DEVICE
    compute_type: str = DEFAULT_COMPUTE_TYPE
    language: Optional[str] = None  # e.g., "sw" for Swahili
    beam_size: int = 5
    vad_filter: bool = True
    word_timestamps: bool = False


class STT:
    """
    Simple wrapper around faster-whisper for Swahili/Sheng.

    - Uses multilingual Whisper models (works for Swahili and code-switching).
    - Defaults to CPU int8 to run on most machines; can be overridden via env.
    """

    def __init__(self, config: Optional[STTConfig] = None):
        self.config = config or STTConfig()
        self._model = None  # type: ignore

    def _ensure_model(self):
        if self._model is None:
            from faster_whisper import WhisperModel  # type: ignore
            self._model = WhisperModel(
                self.config.model_size,
                device=self.config.device,
                compute_type=self.config.compute_type,
            )

    def transcribe(self, audio_path: str, out_txt: Optional[str] = None) -> str:
        """
        Transcribe an audio file to text.
        Returns the transcript string and optionally saves to out_txt.
        """
        self._ensure_model()
        lang = self.config.language
        segments, info = self._model.transcribe(  # type: ignore[union-attr]
            audio_path,
            beam_size=self.config.beam_size,
            vad_filter=self.config.vad_filter,
            language=lang,
            word_timestamps=self.config.word_timestamps,
            condition_on_previous_text=False,
        )

        text_parts = []
        for seg in segments:
            text_parts.append(seg.text)
        text = " ".join(s.strip() for s in text_parts if s and s.strip())

        if out_txt:
            pathlib.Path(out_txt).parent.mkdir(parents=True, exist_ok=True)
            with open(out_txt, "w", encoding="utf-8") as f:
                f.write(text)

        return text
