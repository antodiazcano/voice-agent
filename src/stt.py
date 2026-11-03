"""Script to define the Speech To Text (STT) functionality."""

import wave

import numpy as np
from faster_whisper import WhisperModel


class SpeechToText:
    """Class to define a STT model."""

    def __init__(self, model: str, language: str) -> None:
        """Constructor of the class.

        Args:
            model: Model used for transcribing the text.
            language: ISO language code passed to Whisper.
        """

        self.model = WhisperModel(model, device="cpu", compute_type="int8")
        self.language = language

    def transcribe(self, audio_path: str) -> str:
        """Transcribe a 16 kHz mono, 16-bit PCM WAV file into text.

        Args:
            audio_path: Path to the recorded WAV file.

        Returns:
            Transcribed text.
        """

        with wave.open(audio_path, "rb") as recording:
            pcm = recording.readframes(recording.getnframes())

        norm_constant = 2**15  # for the audio to be in range [-1, 1]
        audio = np.frombuffer(pcm, dtype="<i2").astype(np.float32) / norm_constant
        segments, _ = self.model.transcribe(audio, language=self.language)

        return " ".join(s.text for s in segments).strip()
