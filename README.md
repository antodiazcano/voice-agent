# 🎙️ Agente de Voz

Agente conversacional de voz en consola para Linux. Graba el micrófono con SoX,
transcribe localmente en CPU con `faster-whisper` y cuantización `int8`, detecta el
fin del turno con muletillas y Jev (TypeSafe), consulta al LLM mediante OpenAI y
reproduce la respuesta de `edge-tts` con PipeWire.

**Micrófono → grabación WAV → STT → VAD → LLM → TTS → reproducción**

## Requisitos

- Python **3.12 o superior** y [uv](https://docs.astral.sh/uv/getting-started/installation/).
- Una sesión Linux con PipeWire activo, micrófono y salida de audio disponibles.
- Los comandos `rec` (SoX) y `pw-play` (PipeWire).
- Claves de API de OpenAI y TypeSafe, y conexión a los servicios de detección de
  fin de turno, LLM y síntesis de voz.

En Ubuntu/Debian, instala las herramientas de audio:

```bash
sudo apt-get install sox libsox-fmt-alsa pipewire-bin
```

## Inicio rápido

Ejecuta los comandos desde la raíz del proyecto.

### 1. Instalar las dependencias de Python

```bash
uv sync
```

### 2. Configurar las claves de API

Crea un archivo `.env` en la raíz y sustituye los valores por tus claves:

```dotenv
OPENAI_API_KEY=tu_clave_de_openai
TYPESAFE_API_KEY=tu_clave_de_typesafe
```

### 3. Iniciar el agente

```bash
uv run python -m src.main
```

El primer inicio puede descargar el modelo Whisper si no está en caché y tardar un poco
más, luego será inmediato. Habla cuando aparezca `Listening...`; el agente muestra la
transcripción y la respuesta en la consola y reproduce el audio. Pulsa **Ctrl+C** para
detenerlo.

Cuando aparezca `Procesando (micrófono pausado)...`, espera al siguiente
`Listening...` para volver a hablar: durante el procesamiento y la reproducción
no se graba el micrófono.

## Configuración

Edita [src/config.py](./src/config.py) para cambiar los valores del agente:

| Opción | Valor por defecto |
| :--- | :--- |
| `STTConfig.model` | `small` |
| `STTConfig.language` | `es` |
| `VADConfig.audio_threshold` | `0.1` |
| `VADConfig.sample_rate` | `16000` Hz |
| `VADConfig.jev_threshold` | `0.25` |
| `VADConfig.stop_words` | `("bueno", "eh", "mm", "este")` |
| `LLMConfig.model` | `gpt-4o-mini` |
| `TTSConfig.voice` | `es-ES-AlvaroNeural` |
| `AgentConfig.silence_duration` | `1.0` segundos |
| `AgentConfig.max_duration` | `30.0` segundos |

`LLMConfig.system_prompt` define las instrucciones del asistente; por defecto,
pide respuestas breves en español y sin Markdown.

`VADConfig.audio_threshold` controla el corte de volumen de SoX para detectar
pausas: `0.1` equivale a `10%`. `VADConfig.stop_words` contiene las muletillas que
aplazan la respuesta; se ignoran las mayúsculas y la puntuación.

[src/vad.py](./src/vad.py) usa el modelo `jev-latest` de TypeSafe para decidir
si el texto acumulado está listo para recibir una respuesta.
`VADConfig.jev_threshold` establece la puntuación mínima para responder.

`AgentConfig` define los tiempos de grabación en segundos.
[src/main.py](./src/main.py) pasa estos valores a `voice_agent.run()`.

## Flujo de un turno

```mermaid
sequenceDiagram
    actor Usuario
    participant Agente as VoiceAgent
    participant STT
    participant Detector as Detector de turno
    participant LLM
    participant TTS

    loop Hasta Ctrl+C
        Usuario->>Agente: Voz
        Agente->>Agente: Grabar hasta una pausa o el tiempo máximo
        Agente->>STT: Audio grabado
        STT-->>Agente: Texto
        Agente->>Agente: Acumular texto
        Agente->>Detector: Evaluar texto con muletillas y Jev
        Detector-->>Agente: Esperar o responder

        alt Esperar
            Note over Agente: Conservar texto para la siguiente grabación
        else Responder
            Agente->>LLM: Texto acumulado e historial
            LLM-->>Agente: Respuesta
            Agente->>Agente: Vaciar el texto pendiente
            Agente->>TTS: Sintetizar la respuesta
            TTS-->>Agente: Audio
            Agente-->>Usuario: Reproducir respuesta
        end
    end
```

## Estructura del proyecto

| Archivo | Responsabilidad |
| :--- | :--- |
| [src/main.py](./src/main.py) | Carga `.env`, crea los componentes e inicia el agente. |
| [src/voice_agent.py](./src/voice_agent.py) | Acumula transcripciones y coordina la grabación, la respuesta y la reproducción. |
| [src/vad.py](./src/vad.py) | Decide el fin del turno con muletillas y Jev. |
| [src/stt.py](./src/stt.py) | Carga el WAV y lo transcribe con el modelo Whisper. |
| [src/llm.py](./src/llm.py) | Consulta al LLM y conserva el historial de conversación. |
| [src/tts.py](./src/tts.py) | Sintetiza la respuesta en un archivo MP3. |
| [src/config.py](./src/config.py) | Define los valores de configuración. |
