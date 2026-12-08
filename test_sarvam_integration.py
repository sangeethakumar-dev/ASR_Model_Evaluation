
import time

from backend.stt.sarvam import transcribe_audio


AUDIO_PATH = "audio/tamil_sample.wav"

# Test all four Sarvam modes
SARVAM_MODES = [
    "codemix",
    "translit",
    "transcribe",
    "translate"
]


def test_sarvam_mode(audio_bytes, mode):

    print("\n" + "=" * 60)
    print(f"Sarvam Mode: {mode}")
    print("=" * 60)

    try:
        start_time = time.perf_counter()

        transcription = transcribe_audio(
            audio_bytes=audio_bytes,
            mode=mode
        )

        elapsed_time = time.perf_counter() - start_time

        print("\nTranscription:")
        print(transcription)

        print(f"\nResponse Time: {elapsed_time:.2f} seconds")
        print(f"\nSarvam {mode} test successful!")

    except Exception as error:
        print(f"\nSarvam {mode} test failed!")
        print(type(error).__name__, error)


def main():

    print("Reading test audio...")

    with open(AUDIO_PATH, "rb") as audio_file:
        audio_bytes = audio_file.read()

    for mode in SARVAM_MODES:
        test_sarvam_mode(
            audio_bytes,
            mode
        )


if __name__ == "__main__":
    main()
