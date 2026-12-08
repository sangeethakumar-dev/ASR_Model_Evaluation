
import asyncio

from backend.stt.sarvam import transcribe_audio as sarvam_transcribe
from backend.stt.chariot import transcribe_audio as chariot_transcribe
from backend.stt.whisper import transcribe_audio as whisper_transcribe


def transcribe_with_model(
    model_name: str,
    audio_bytes: bytes,
    sarvam_mode: str = "codemix",
    chariot_latency: str = "balanced",
    chariot_style: str = "codemix"
) -> str:
    """
    Route audio to the selected STT provider.

    Sarvam modes:
        codemix, translit, transcribe, translate

    Chariot latency modes:
        balanced, high_accuracy

    Chariot writing styles:
        codemix, native

    Whisper:
        whisper-large-v3 through Groq API
    """

    if not audio_bytes:
        raise ValueError("Audio input is empty.")

    model_name = model_name.strip().lower()

    # Sarvam AI
    if model_name in ["sarvam", "sarvam ai", "saaras"]:
        return sarvam_transcribe(
            audio_bytes=audio_bytes,
            mode=sarvam_mode
        )

    # Chariot
    elif model_name in ["chariot", "chariot-1"]:
        return asyncio.run(
            chariot_transcribe(
                audio_bytes=audio_bytes,
                latency_mode=chariot_latency,
                style=chariot_style
            )
        )

    # Whisper through Groq
    elif model_name in [
        "whisper",
        "whisper-large-v3",
        "groq"
    ]:
        return whisper_transcribe(
            audio_bytes=audio_bytes,
            language="ta"
        )

    else:
        raise ValueError(
            f"Unsupported STT model: {model_name}"
        )
