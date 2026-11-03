"""Script to define the Voice Activity Detection (VAD) functionality."""

import re

from typesafe_sdk import Noul, TypeSafeClient


class VoiceActivityDetection:
    """Class to define a VAD."""

    def __init__(
        self,
        audio_threshold: float,
        sample_rate: int,
        jev_threshold: float,
        stop_words: tuple[str, ...],
    ) -> None:
        """Constructor of the class.

        Args:
            audio_threshold: Normalized volume cutoff for microphone pause detection.
            sample_rate: Microphone recording sample rate in Hz.
            jev_threshold: Minimum score Jev needs to give to answer.
            stop_words: Fillers that indicate the user is still speaking.
        """

        self.client = TypeSafeClient(model="jev-latest")
        self.audio_threshold = audio_threshold
        self.jev_threshold = jev_threshold
        self.sample_rate = sample_rate
        self.stop_words = stop_words

    def _filter_stop_words(self, text: str) -> bool:
        """Allow nonempty text that does not end in a filler, ignoring punctuation.

        Args:
            text: Text to check.

        Return:
            True if the text can be checked by Jev, False otherwise.
        """

        words = re.findall(r"\w+", text.lower())

        if not words:
            return False

        return words[-1] not in self.stop_words

    def _filter_jev(self, text: str) -> bool:
        """Decides if the LLM should answer or not.

        Args:
            text: Text to check.

        Return:
            True if the user audio should be answered, False otherwise.
        """

        instructions = (
            "You are an assistant and have to decide if you should answer to the user "
            "audio or you should wait. Should you answer or you should wait until the"
            "user finished the speech?"
        )
        response = self.client.system_one(
            state=text,
            questions={"should_answer": Noul(instructions=instructions)},
        )
        score = response.nouls["should_answer"].noul

        return score >= self.jev_threshold

    def turn_finished(self, text: str) -> bool:
        """Decides if the voice agent should answer to the user.

        Args:
            text: Current user query.

        Returns:
            True if the agent should respond to the user and False otherwise.
        """

        if not self._filter_stop_words(text):
            return False

        return self._filter_jev(text)
