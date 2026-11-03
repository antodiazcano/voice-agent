"""Configuration of the project."""

from dataclasses import dataclass


@dataclass
class STTConfig:
    """Class for the configuration of the STT."""

    model: str = "small"
    language: str = "es"


@dataclass
class VADConfig:
    """Class for the configuration of the VAD."""

    audio_threshold: float = 0.1
    sample_rate: int = 16_000
    jev_threshold: float = 0.25
    stop_words: tuple[str, ...] = ("bueno", "eh", "mm", "este")


@dataclass
class TTSConfig:
    """Class for the configuration of the TTS."""

    voice: str = "es-ES-AlvaroNeural"


@dataclass
class LLMConfig:
    """Class for the configuration of the LLM."""

    model: str = "gpt-4o-mini"
    system_prompt: str = (
        "Eres un asistente de voz. Responde en español, breve y sin markdown."
    )


@dataclass
class AgentConfig:
    """Class for the configuration of the pipeline."""

    silence_duration: float = 1.0
    max_duration: float = 30.0


@dataclass
class Config:
    """Main configuration class."""

    stt = STTConfig()
    vad = VADConfig()
    tts = TTSConfig()
    llm = LLMConfig()
    agent = AgentConfig()


config = Config()
