
import os
import time
import wave
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq
from jiwer import process_words, process_characters


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise ValueError("GROQ_API_KEY not found in .env file")

AUDIO_FILE = "audio/tamil_sample.wav"

MODEL_NAME = "whisper-large-v3"
LANGUAGE = "ta"


# Prompt for Tamil-English code-mixed transcription
PROMPT = (
    "This is a natural conversation containing both Tamil and English. "
    "The speaker may switch between Tamil and English within the same sentence. "
    "Transcribe every Tamil word using Tamil script. "
    "Transcribe every English word using English script. "
    "Preserve the original language of each spoken word. "
    "Do not translate Tamil words into English. "
    "Do not translate English words into Tamil. "
    "Do not convert Tamil speech into English sentences. "
    "Preserve code-mixed Tamil-English speech exactly as spoken. "
    "Pay special attention to names and English technical terms. "
    "Maintain the original wording as accurately as possible."
)


# Ground-truth Codemix reference
REFERENCE = (
    "Hello guys, this is Sangeetha. "
    "இன்னைக்கு நான் ஒரு new speech to text "
    "module-ல work பண்ணிட்டு இருக்கேன்."
)


# --------------------------------------------------
# AUDIO VALIDATION
# --------------------------------------------------

if not Path(AUDIO_FILE).exists():
    raise FileNotFoundError(
        f"Audio file not found: {AUDIO_FILE}"
    )

with wave.open(AUDIO_FILE, "rb") as wav:

    audio_duration = (
        wav.getnframes() / wav.getframerate()
    )


# --------------------------------------------------
# INITIALIZE GROQ CLIENT
# --------------------------------------------------

client = Groq(api_key=API_KEY)


# --------------------------------------------------
# DISPLAY CONFIGURATION
# --------------------------------------------------

print("\n========== WHISPER ASR EVALUATION ==========")

print("Provider: Groq API")
print("Model:", MODEL_NAME)
print("Language:", LANGUAGE)
print("Audio file:", AUDIO_FILE)
print(f"Audio duration: {audio_duration:.3f} seconds")


# --------------------------------------------------
# TRANSCRIPTION
# --------------------------------------------------

print("\nSending audio to Whisper...")

start_time = time.perf_counter()

with open(AUDIO_FILE, "rb") as audio_file:

    transcription = client.audio.transcriptions.create(
        file=(
            os.path.basename(AUDIO_FILE),
            audio_file.read()
        ),
        model=MODEL_NAME,
        language=LANGUAGE,
        prompt=PROMPT,
        response_format="json",
        temperature=0.0
    )

transcription_time = (
    time.perf_counter() - start_time
)

predicted_text = transcription.text.strip()

if not predicted_text:
    raise RuntimeError(
        "Whisper returned an empty transcription."
    )


# --------------------------------------------------
# ACTUAL VS PREDICTED EVALUATION
# --------------------------------------------------

word_result = process_words(
    REFERENCE,
    predicted_text
)

char_result = process_characters(
    REFERENCE,
    predicted_text
)

wer = word_result.wer
cer = char_result.cer


# --------------------------------------------------
# DISPLAY TRANSCRIPTION RESULTS
# --------------------------------------------------

print("\n========== ACTUAL / REFERENCE ==========")
print(REFERENCE)

print("\n========== PREDICTED / WHISPER OUTPUT ==========")
print(predicted_text)


# --------------------------------------------------
# WORD ERROR RATE
# --------------------------------------------------

print("\n========== WORD ERROR RATE (WER) ==========")

print(f"WER: {wer * 100:.2f}%")
print("Word substitutions:", word_result.substitutions)
print("Word deletions:", word_result.deletions)
print("Word insertions:", word_result.insertions)


# --------------------------------------------------
# CHARACTER ERROR RATE
# --------------------------------------------------

print("\n========== CHARACTER ERROR RATE (CER) ==========")

print(f"CER: {cer * 100:.2f}%")
print("Character substitutions:", char_result.substitutions)
print("Character deletions:", char_result.deletions)
print("Character insertions:", char_result.insertions)


# --------------------------------------------------
# PERFORMANCE METRICS
# --------------------------------------------------

rtf = transcription_time / audio_duration

print("\n========== PERFORMANCE ==========")

print(f"Audio duration: {audio_duration:.3f} seconds")
print(f"API transcription time: {transcription_time:.3f} seconds")
print(f"Real-time factor (RTF): {rtf:.3f}")


print("\nWhisper evaluation completed successfully!")
