
import asyncio
import json
import os
import time
import wave
from urllib.parse import urlencode

import websockets
from dotenv import load_dotenv
from jiwer import process_words, process_characters


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

load_dotenv()

API_KEY = os.getenv("CHARIOT_API_KEY")
AUDIO_FILE = "audio/tamil_sample.wav"

if not API_KEY:
    raise ValueError("CHARIOT_API_KEY missing in .env")


# --------------------------------------------------
# GROUND-TRUTH REFERENCES
# --------------------------------------------------

CODEMIX_REFERENCE = (
    "Hello guys, this is Sangeetha. "
    "இன்னைக்கு நான் ஒரு new speech to text "
    "module-ல work பண்ணிட்டு இருக்கேன்."
)

NATIVE_REFERENCE = (
    "ஹலோ காய்ஸ், திஸ் இஸ் சங்கீதா. "
    "இன்னைக்கு நான் ஒரு நியூ ஸ்பீச் டு டெக்ஸ்ட் "
    "மாடியூல்ல வொர்க் பண்ணிட்டு இருக்கேன்."
)

REFERENCES = {
    "codemix": CODEMIX_REFERENCE,
    "native": NATIVE_REFERENCE
}


# --------------------------------------------------
# CHARIOT CONFIGURATIONS
# --------------------------------------------------

CONFIGURATIONS = [
    {"mode": "balanced", "style": "codemix"},
    {"mode": "balanced", "style": "native"},
    {"mode": "high_accuracy", "style": "codemix"},
    {"mode": "high_accuracy", "style": "native"}
]


# --------------------------------------------------
# EVALUATE ONE CONFIGURATION
# --------------------------------------------------

async def evaluate_configuration(
    pcm,
    sample_rate,
    audio_duration,
    mode,
    style
):

    print("\n" + "=" * 70)
    print(f"LATENCY MODE: {mode}")
    print(f"WRITING STYLE: {style}")
    print("=" * 70)

    # Select matching reference
    reference = REFERENCES[style]

    # Construct WebSocket URL dynamically
    params = urlencode({
        "audio_format": "pcm_16000",
        "mode": mode,
        "style": style
    })

    url = f"wss://api.chariot.in/v1/asr/ws?{params}"

    headers = {
        "chariotai-api-key": API_KEY
    }

    start_time = time.perf_counter()

    first_partial_latency = None
    committed_transcripts = []
    final_text = ""

    async with websockets.connect(
        url,
        additional_headers=headers
    ) as ws:

        event = json.loads(await ws.recv())

        if event.get("type") != "session.started":
            raise RuntimeError(
                f"Chariot session failed: {event}"
            )

        print("\nChariot session started!")

        async def send_audio():

            chunk_size = sample_rate * 2 // 10

            for i in range(0, len(pcm), chunk_size):
                await ws.send(pcm[i:i + chunk_size])
                await asyncio.sleep(0.1)

            await ws.send(json.dumps({
                "type": "input.done"
            }))

        sender = asyncio.create_task(send_audio())

        try:

            async for message in ws:

                event = json.loads(message)
                event_type = event.get("type")

                # Capture first partial response
                if event_type in [
                    "transcript.delta",
                    "transcript.partial"
                ]:

                    if first_partial_latency is None:
                        first_partial_latency = (
                            time.perf_counter() - start_time
                        )

                elif event_type == "transcript.committed":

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

                    break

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

    total_elapsed = time.perf_counter() - start_time

    if not final_text:
        raise RuntimeError(
            "Chariot returned an empty transcription."
        )

    # --------------------------------------------------
    # WER AND CER
    # --------------------------------------------------

    word_result = process_words(
        reference,
        final_text
    )

    char_result = process_characters(
        reference,
        final_text
    )

    # --------------------------------------------------
    # DISPLAY TRANSCRIPTIONS
    # --------------------------------------------------

    print("\n========== ACTUAL / REFERENCE ==========")
    print(reference)

    print("\n========== PREDICTED / CHARIOT OUTPUT ==========")
    print(final_text)

    # --------------------------------------------------
    # WER
    # --------------------------------------------------

    print("\n========== WORD ERROR RATE (WER) ==========")

    print(f"WER: {word_result.wer * 100:.2f}%")
    print("Word substitutions:", word_result.substitutions)
    print("Word deletions:", word_result.deletions)
    print("Word insertions:", word_result.insertions)

    # --------------------------------------------------
    # CER
    # --------------------------------------------------

    print("\n========== CHARACTER ERROR RATE (CER) ==========")

    print(f"CER: {char_result.cer * 100:.2f}%")
    print("Character substitutions:", char_result.substitutions)
    print("Character deletions:", char_result.deletions)
    print("Character insertions:", char_result.insertions)

    # --------------------------------------------------
    # PERFORMANCE
    # --------------------------------------------------

    rtf = total_elapsed / audio_duration

    print("\n========== PERFORMANCE ==========")

    print(f"Audio duration: {audio_duration:.3f} seconds")

    if first_partial_latency is not None:
        print(
            f"First partial latency: "
            f"{first_partial_latency:.3f} seconds"
        )
    else:
        print("First partial latency: Not received")

    print(f"Total elapsed time: {total_elapsed:.3f} seconds")
    print(f"Real-time factor: {rtf:.3f}")

    print("\nConfiguration evaluation completed!")


# --------------------------------------------------
# MAIN
# --------------------------------------------------

async def main():

    # Validate audio file
    if not os.path.exists(AUDIO_FILE):
        raise FileNotFoundError(
            f"Audio file not found: {AUDIO_FILE}"
        )

    with wave.open(AUDIO_FILE, "rb") as wav:

        channels = wav.getnchannels()
        sample_width = wav.getsampwidth()
        sample_rate = wav.getframerate()

        if channels != 1:
            raise ValueError("Audio must be mono.")

        if sample_width != 2:
            raise ValueError("Audio must be 16-bit PCM.")

        if sample_rate != 16000:
            raise ValueError(
                f"Audio must be 16000 Hz. Received {sample_rate} Hz."
            )

        pcm = wav.readframes(wav.getnframes())

    audio_duration = len(pcm) / (sample_rate * 2)

    print("\n========== CHARIOT ASR EVALUATION ==========")
    print("Audio file:", AUDIO_FILE)
    print(f"Audio duration: {audio_duration:.3f} seconds")
    print("Configurations:", len(CONFIGURATIONS))

    # Run all four configurations
    for config in CONFIGURATIONS:

        try:

            await evaluate_configuration(
                pcm=pcm,
                sample_rate=sample_rate,
                audio_duration=audio_duration,
                mode=config["mode"],
                style=config["style"]
            )

        except Exception as error:

            print("\nConfiguration evaluation failed!")
            print("Latency mode:", config["mode"])
            print("Writing style:", config["style"])
            print(type(error).__name__, error)

    print("\n========== CHARIOT EVALUATION COMPLETED ==========")


if __name__ == "__main__":
    asyncio.run(main())
