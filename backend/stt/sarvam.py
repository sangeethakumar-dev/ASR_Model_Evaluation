
import io
import os
from dotenv import load_dotenv
from sarvamai import SarvamAI

load_dotenv()


def transcribe_audio(
    audio_bytes: bytes,
    mode: str = "codemix"
) -> str:
    """
    Transcribe audio using Sarvam AI Saaras V4.

    Parameters:
        audio_bytes: Input audio bytes.
        mode: codemix, translit, transcribe, or translate.

    Returns:
        Transcribed text.
    """

    api_key = os.getenv("SARVAM_API_KEY")

    if not api_key:
        raise ValueError(
            "SARVAM_API_KEY is missing from the .env file."
        )

    if not audio_bytes:
        raise ValueError("Audio input is empty.")

    # Validate Sarvam mode
    allowed_modes = {
        "codemix",
        "translit",
        "transcribe",
        "translate"
    }

    if mode not in allowed_modes:
        raise ValueError(
            f"Invalid Sarvam mode: {mode}. "
            f"Choose from {allowed_modes}."
        )

    # Initialize Sarvam client
    client = SarvamAI(
        api_subscription_key=api_key
    )

    # Prepare audio file
    audio_file = io.BytesIO(audio_bytes)
    audio_file.name = "recording.wav"

    # Send audio to Sarvam API
    response = client.speech_to_text.transcribe(
        file=audio_file,
        model="saaras:v4",
        mode=mode,
        language_code="ta-IN"
    )

    transcript = response.transcript

    if not transcript or not transcript.strip():
        raise RuntimeError(
            "Sarvam returned an empty transcription."
        )

    return transcript.strip()
