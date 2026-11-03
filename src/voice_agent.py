"""Script to define the Voice Agent."""

import os
import shutil
import subprocess
import tempfile

from src.llm import LLM
from src.stt import SpeechToText
from src.tts import TextToSpeech
from src.vad import VoiceActivityDetection


class VoiceAgent:
    """Class to define the Voice Agent."""

    def __init__(
        self,
        vad: VoiceActivityDetection,
        stt: SpeechToText,
        llm: LLM,
        tts: TextToSpeech,
    ) -> None:
        """Constructor of the class.

        Args:
            vad: VAD model.
            stt: STT model.
            llm: LLM model.
            tts: TTS model.
        """

        self.vad = vad
        self.stt = stt
        self.llm = llm
        self.tts = tts

        self.current_user_text = ""

    def _run_turn(self, audio_path: str) -> None:
        """Process a recorded turn and play the synthesized reply.

        Args:
            audio_path: Path to the recorded user audio file.
        """

        # STT
        user_text = self.stt.transcribe(audio_path)
        print(f"Transcripción del fragmento: {user_text!r}", flush=True)

        # VAD
        self.current_user_text += user_text + " "
        agent_should_answer = self.vad.turn_finished(self.current_user_text)
        if not agent_should_answer:
            return

        print(f"\nUser: {self.current_user_text}")

        # LLM
        reply = self.llm.ask_llm(self.current_user_text)
        self.current_user_text = ""
        print(f"\nAssistant: {reply}")

        # TTS
        reply_path = self.tts.synthesize(reply)

        # Play audio
        self._play(reply_path)

    @staticmethod
    def _play(audio_path: str) -> None:
        """Obtains the path of the audio, plays it, and deletes it.

        Args:
            audio_path: Path where the audio is stored.

        Raises:
            RuntimeError: If the audio is not found.
        """

        player = shutil.which("pw-play")
        if player is None:
            raise RuntimeError("Error creating the audio file")
        subprocess.run([player, audio_path], check=True)
        os.remove(audio_path)

    def _record(
        self, audio_path: str, silence_duration: float, max_duration: float
    ) -> None:
        """Start recording immediately and stop after a pause or the duration limit.

        Args:
            audio_path: Path where the recorded user audio will be saved.
            silence_duration: Seconds of silence that finish a user turn.
            max_duration: Maximum user turn length in seconds, to bound audio size.
        """

        sample_rate = self.vad.sample_rate
        silence_threshold = f"{self.vad.audio_threshold * 100}%"
        subprocess.run(
            ["rec", "-q", "-r", str(sample_rate), "-c", "1", "-b", "16", audio_path]
            + ["silence", "0", "1", str(silence_duration), silence_threshold]
            + ["trim", "0", str(max_duration)],
            stdin=subprocess.DEVNULL,
            check=True,
        )

    def run(self, silence_duration: float, max_duration: float) -> None:
        """Listen and reply until Ctrl+C, ending the user turn after a pause.

        Args:
            silence_duration: Seconds of silence that finish a user turn.
            max_duration: Maximum user turn length in seconds, to bound audio size.
        """

        try:
            while True:
                with tempfile.TemporaryDirectory(prefix="voice-agent-") as directory:
                    audio_path = os.path.join(directory, "recording.wav")
                    print("\nListening... (Ctrl+C to stop)")
                    self._record(audio_path, silence_duration, max_duration)
                    print("Procesando (micrófono pausado)...", flush=True)
                    self._run_turn(audio_path)
        except KeyboardInterrupt:
            pass
