
import asyncio
import io
import json
import os
import wave
from urllib.parse import urlencode

import websockets
from dotenv import load_dotenv

load_dotenv()


async def transcribe_audio(
    audio_bytes: bytes,
    latency_mode: str = "balanced",
    style: str = "codemix"
) -> str:
    """
    Transcribe audio using Chariot ASR.

    Parameters:
        audio_bytes: Input WAV audio bytes.
        latency_mode: balanced or high_accuracy.
        style: codemix or native.

    Returns:
        Final transcription text.
    """

    api_key = os.getenv("CHARIOT_API_KEY")

    if not api_key:
        raise ValueError("CHARIOT_API_KEY is missing from .env")

    if not audio_bytes:
        raise ValueError("Audio input is empty.")

    # Validate latency mode
    allowed_modes = {"balanced", "high_accuracy"}

    if latency_mode not in allowed_modes:
        raise ValueError(
            f"Invalid latency mode: {latency_mode}. "
            f"Choose from {allowed_modes}."
        )

    # Validate writing style
    allowed_styles = {"codemix", "native"}

    if style not in allowed_styles:
        raise ValueError(
            f"Invalid writing style: {style}. "
            f"Choose from {allowed_styles}."
        )

    # Validate WAV audio format
    try:
        with wave.open(io.BytesIO(audio_bytes), "rb") as wav:
            channels = wav.getnchannels()
            sample_width = wav.getsampwidth()
            sample_rate = wav.getframerate()
            pcm = wav.readframes(wav.getnframes())

    except wave.Error as error:
        raise ValueError(f"Invalid WAV audio: {error}") from error

    if channels != 1:
        raise ValueError("Audio must be mono.")

    if sample_width != 2:
        raise ValueError("Audio must be 16-bit PCM.")

    if sample_rate != 16000:
        raise ValueError(
            f"Audio must be 16000 Hz. Received {sample_rate} Hz."
        )

    if not pcm:
        raise ValueError("No audio data found.")

    # Configure Chariot WebSocket URL
    params = urlencode({
        "audio_format": "pcm_16000",
        "mode": latency_mode,
        "style": style,
        "language": "ta"
    })

    url = f"wss://api.chariot.in/v1/asr/ws?{params}"

    headers = {
        "chariotai-api-key": api_key
    }

    committed_transcripts = []

    async with websockets.connect(
        url,
        additional_headers=headers
    ) as ws:

        # Wait for session confirmation
        event = json.loads(await ws.recv())

        if event.get("type") != "session.started":
            raise RuntimeError(
                f"Chariot session failed: {event}"
            )

        async def send_audio():
            chunk_size = sample_rate * 2 // 10

            for i in range(0, len(pcm), chunk_size):
                await ws.send(pcm[i:i + chunk_size])
                await asyncio.sleep(0.1)

            await ws.send(
                json.dumps({"type": "input.done"})
            )

        sender = asyncio.create_task(send_audio())

        try:
            async for message in ws:

                event = json.loads(message)
                event_type = event.get("type")

                if event_type == "transcript.committed":
                    committed_transcripts.append(
                        event.get("text", "")
                    )

                elif event_type == "transcript.done":

                    final_text = " ".join(
                        text.strip()
                        for text in (
                            committed_transcripts
                            + [event.get("text", "")]
                        )
                        if text.strip()
                    )

                    if not final_text:
                        raise RuntimeError(
                            "Chariot returned an empty transcript."
                        )

                    await sender
                    return final_text

                elif event_type == "error":
                    raise RuntimeError(
                        f"Chariot error: {event}"
                    )

        finally:
            if not sender.done():
                sender.cancel()

            await asyncio.gather(
                sender,
                return_exceptions=True
            )

    raise RuntimeError(
        "Chariot transcription did not complete."
    )
