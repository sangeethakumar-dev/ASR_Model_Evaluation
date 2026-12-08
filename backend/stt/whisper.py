
import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv()


def transcribe_audio(
    audio_bytes: bytes,
    language: str = "ta"
) -> str:
    """
    Transcribe Tamil-English audio using Groq Whisper Large V3.
    """

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing from .env")

    if not audio_bytes:
        raise ValueError("Audio input is empty.")

    client = Groq(api_key=api_key)

    prompt = (
    "This is a natural conversation containing both Tamil and English. "
    "The speaker may switch between Tamil and English within the same sentence. "
    "Transcribe every Tamil word using Tamil script. "
    "Transcribe every English word using English script. "
    "Preserve the original language of each spoken word. "
    "Do not translate Tamil words into English. "
    "Do not translate English words into Tamil. "
    "Do not convert Tamil speech into English sentences. "
    "Preserve code-mixed Tamil-English speech as spoken. "
    "Maintain the original meaning and wording as accurately as possible."
)

    response = client.audio.transcriptions.create(
        file=("recording.wav", audio_bytes),
        model="whisper-large-v3",
        language=language,
        prompt=prompt,
        response_format="json",
        temperature=0.0
    )

    transcript = response.text.strip()

    if not transcript:
        raise RuntimeError("Groq Whisper returned an empty transcript.")

    return transcript
