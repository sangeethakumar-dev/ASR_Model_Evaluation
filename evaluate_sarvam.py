
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from sarvamai import SarvamAI
from jiwer import process_words, process_characters

load_dotenv()

API_KEY = os.getenv("SARVAM_API_KEY")

if not API_KEY:
    raise ValueError("SARVAM_API_KEY not found in .env")

AUDIO_FILE = "audio/tamil_sample.wav"
MODEL = "saaras:v4"

# Ground-truth reference transcripts for each Sarvam mode
REFERENCES = {
    "codemix": (
        "Hello guys, this is Sangeetha. "
        "இன்னைக்கு நான் ஒரு new speech to text "
        "module-ல work பண்ணிட்டு இருக்கேன்."
    ),

    "translit": (
        "Hello guys, this is Sangeetha. "
        "Inaikku naan oru new speech to text "
        "module-la work pannittu irukken."
    ),

    "transcribe": (
        "ஹலோ காய்ஸ், திஸ் இஸ் சங்கீதா. "
        "இன்னைக்கு நான் ஒரு நியூ ஸ்பீச் டு டெக்ஸ்ட் "
        "மாடியூல்ல வொர்க் பண்ணிட்டு இருக்கேன்."
    ),

    "translate": (
        "Hello guys, this is Sangeetha. "
        "Today I am working on a new speech-to-text module."
    )
}


def evaluate_sarvam():

    if not Path(AUDIO_FILE).exists():
        raise FileNotFoundError(
            f"Audio file not found: {AUDIO_FILE}"
        )

    client = SarvamAI(
        api_subscription_key=API_KEY
    )

    print("\n========== SARVAM ASR EVALUATION ==========")
    print("Model:", MODEL)
    print("Audio file:", AUDIO_FILE)

    for mode, reference in REFERENCES.items():

        print("\n" + "=" * 65)
        print(f"SARVAM MODE: {mode.upper()}")
        print("=" * 65)

        # Call Sarvam API
        start_time = time.perf_counter()

        with open(AUDIO_FILE, "rb") as audio:
            response = client.speech_to_text.transcribe(
                file=audio,
                model=MODEL,
                mode=mode
            )

        elapsed = time.perf_counter() - start_time

        hypothesis = response.transcript.strip()

        if not hypothesis:
            print("Sarvam returned an empty transcription.")
            continue

        # Calculate WER
        word_result = process_words(
            reference,
            hypothesis
        )

        # Calculate CER
        char_result = process_characters(
            reference,
            hypothesis
        )

        # Display reference and predicted text
        print("\nACTUAL / REFERENCE:")
        print(reference)

        print("\nPREDICTED / SARVAM OUTPUT:")
        print(hypothesis)

        # WER results
        print("\n========== WORD ERROR RATE (WER) ==========")

        print(f"WER: {word_result.wer * 100:.2f}%")
        print("Word substitutions:", word_result.substitutions)
        print("Word deletions:", word_result.deletions)
        print("Word insertions:", word_result.insertions)

        # CER results
        print("\n========== CHARACTER ERROR RATE (CER) ==========")

        print(f"CER: {char_result.cer * 100:.2f}%")
        print("Character substitutions:", char_result.substitutions)
        print("Character deletions:", char_result.deletions)
        print("Character insertions:", char_result.insertions)

        # API response time
        print("\n========== PERFORMANCE ==========")
        print(f"API response time: {elapsed:.3f} seconds")

        print(f"\n{mode.upper()} evaluation completed!")


if __name__ == "__main__":
    evaluate_sarvam()
