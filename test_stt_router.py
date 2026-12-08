
import time

from backend.stt.stt_router import transcribe_with_model


AUDIO_PATH = "audio/tamil_sample.wav"


# Four Sarvam configurations
SARVAM_CONFIGURATIONS = [
    {"mode": "codemix"},
    {"mode": "translit"},
    {"mode": "transcribe"},
    {"mode": "translate"}
]


# Four Chariot configurations
CHARIOT_CONFIGURATIONS = [
    {"latency": "balanced", "style": "codemix"},
    {"latency": "balanced", "style": "native"},
    {"latency": "high_accuracy", "style": "codemix"},
    {"latency": "high_accuracy", "style": "native"}
]


def run_test(
    model_name,
    audio_bytes,
    sarvam_mode="codemix",
    chariot_latency="balanced",
    chariot_style="codemix"
):
    print("\n" + "=" * 60)
    print(f"Model: {model_name}")

    if model_name == "Sarvam AI":
        print(f"Sarvam Mode: {sarvam_mode}")

    elif model_name == "Chariot":
        print(f"Latency Mode: {chariot_latency}")
        print(f"Writing Style: {chariot_style}")

    print("=" * 60)

    try:
        start_time = time.perf_counter()

        transcription = transcribe_with_model(
            model_name=model_name,
            audio_bytes=audio_bytes,
            sarvam_mode=sarvam_mode,
            chariot_latency=chariot_latency,
            chariot_style=chariot_style
        )

        elapsed_time = time.perf_counter() - start_time

        print("\nTranscription:")
        print(transcription)

        print(f"\nResponse Time: {elapsed_time:.2f} seconds")
        print(f"{model_name} test successful!")

    except Exception as error:
        print("\nTest failed!")
        print(type(error).__name__, error)


def main():

    print("Reading test audio...")

    with open(AUDIO_PATH, "rb") as audio_file:
        audio_bytes = audio_file.read()

    # Test all four Sarvam modes
    for config in SARVAM_CONFIGURATIONS:
        run_test(
            model_name="Sarvam AI",
            audio_bytes=audio_bytes,
            sarvam_mode=config["mode"]
        )

    # Test all four Chariot configurations
    for config in CHARIOT_CONFIGURATIONS:
        run_test(
            model_name="Chariot",
            audio_bytes=audio_bytes,
            chariot_latency=config["latency"],
            chariot_style=config["style"]
        )

    # Test Whisper
    run_test(
        model_name="Whisper",
        audio_bytes=audio_bytes
    )


if __name__ == "__main__":
    main()
