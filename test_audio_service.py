
import wave

from backend.services.audio_service import process_moi_audio


def main():

    audio_path = "audio/moi_Sample.m4a"

    print("\nReading test audio...")

    with open(audio_path, "rb") as audio_file:
        audio_bytes = audio_file.read()

    print("Audio loaded successfully!")

    print("\n========== AUDIO SERVICE TEST ==========")

    try:

        result = process_moi_audio(
            audio_bytes=audio_bytes,
            model_name="Sarvam AI",
            sarvam_mode="codemix",
            recording_started_at="TEST_RECORDING_START"
        )

        print("\n========== TRANSCRIPTION ==========")
        print(result["transcription"])

        print("\n========== GEMINI EXTRACTED DETAILS ==========")

        for field, value in result["extracted_data"].items():
            print(f"{field}: {value}")

        print("\n========== PERFORMANCE ==========")

        for metric, value in result["performance"].items():
            print(f"{metric}: {value} seconds")

        print("\n========== TEST COMPLETED ==========")

    except Exception as error:

        print("\nAUDIO SERVICE TEST FAILED!")
        print(type(error).__name__, error)


if __name__ == "__main__":
    main()
