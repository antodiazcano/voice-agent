"""Script to define the Text To Speech (TTS) functionality."""

import asyncio
import tempfile

import edge_tts


class TextToSpeech:
    """Class to define a TTS model."""

    def __init__(self, voice: str) -> None:
        """Constructor of the class.

        Args:
            voice: Edge-TTS voice identifier.
        """

        self.voice = voice

    def synthesize(self, text: str) -> str:
        """Synthesize text into speech and save it to a temporary MP3 file.

        Args:
            text: Text content to convert to speech.

        Returns:
            File path to the generated MP3 audio.
        """

        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
            path = f.name
        asyncio.run(edge_tts.Communicate(text, self.voice).save(path))

        return path
