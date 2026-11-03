"""Start the voice agent with ``python -m src.main``."""

from dotenv import load_dotenv
from openai import OpenAI

from src.config import config
from src.llm import LLM
from src.stt import SpeechToText
from src.tts import TextToSpeech
from src.vad import VoiceActivityDetection
from src.voice_agent import VoiceAgent


def main() -> None:
    """Create the speech components and start listening."""

    load_dotenv()

    vad = VoiceActivityDetection(
        config.vad.audio_threshold,
        config.vad.sample_rate,
        config.vad.jev_threshold,
        config.vad.stop_words,
    )
    stt = SpeechToText(config.stt.model, config.stt.language)
    llm = LLM(OpenAI(), config.llm.model, config.llm.system_prompt)
    tts = TextToSpeech(config.tts.voice)

    voice_agent = VoiceAgent(vad, stt, llm, tts)
    voice_agent.run(
        silence_duration=config.agent.silence_duration,
        max_duration=config.agent.max_duration,
    )


if __name__ == "__main__":
    main()
