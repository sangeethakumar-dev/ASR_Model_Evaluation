
from backend.stt.whisper import transcribe_audio


def main():

    audio_path = "audio/tamil_sample.wav"

    print("Reading test audio...")

    with open(audio_path, "rb") as audio_file:
        audio_bytes = audio_file.read()

    print("Sending audio to Groq Whisper...")

    try:
        transcription = transcribe_audio(
            audio_bytes,
            language="ta"
        )

        print("\nWhisper Large V3 Transcription:")
        print(transcription)

        print("\nWhisper integration successful!")

    except Exception as error:
        print("\nWhisper integration failed!")
        print(type(error).__name__, error)


if __name__ == "__main__":
    main()
