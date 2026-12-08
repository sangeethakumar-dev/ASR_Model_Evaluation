
import asyncio

from backend.stt.chariot import transcribe_audio


AUDIO_PATH = "audio/tamil_sample.wav"

# Test all four Chariot configurations
CONFIGURATIONS = [
    {
        "latency_mode": "balanced",
        "style": "codemix"
    },
    {
        "latency_mode": "balanced",
        "style": "native"
    },
    {
        "latency_mode": "high_accuracy",
        "style": "codemix"
    },
    {
        "latency_mode": "high_accuracy",
        "style": "native"
    }
]


async def test_configuration(audio_bytes, config):

    latency_mode = config["latency_mode"]
    style = config["style"]

    print("\n" + "=" * 60)
    print(f"Latency Mode : {latency_mode}")
    print(f"Writing Style: {style}")
    print("=" * 60)

    try:
        transcription = await transcribe_audio(
            audio_bytes=audio_bytes,
            latency_mode=latency_mode,
            style=style
        )

        print("\nTranscription:")
        print(transcription)

        print("\nChariot test successful!")

    except Exception as error:
        print("\nChariot test failed!")
        print(type(error).__name__, error)


async def main():

    print("Reading test audio...")

    with open(AUDIO_PATH, "rb") as audio_file:
        audio_bytes = audio_file.read()

    for config in CONFIGURATIONS:
        await test_configuration(
            audio_bytes,
            config
        )


if __name__ == "__main__":
    asyncio.run(main())
