
import os
import time
from pathlib import Path
from dotenv import load_dotenv
from sarvamai import SarvamAI

# Load environment variables
load_dotenv()

API_KEY = os.getenv("SARVAM_API_KEY")

if not API_KEY:
    raise ValueError("SARVAM_API_KEY not found in .env file")

# Audio configuration
AUDIO_FILE = "audio/tamil_sample.wav"
MODEL = "saaras:v4"
MODE = "transcribe"

# Initialize Sarvam client
client = SarvamAI(
    api_subscription_key=API_KEY
)

print("\n========== SARVAM ASR TEST ==========")
print("Model:", MODEL)
print("Language: Auto")
print("Mode:", MODE)

# Check audio file
if not Path(AUDIO_FILE).exists():
    raise FileNotFoundError(f"Audio not found: {AUDIO_FILE}")

# Measure API response time
start_time = time.perf_counter()

with open(AUDIO_FILE, "rb") as audio:
    response = client.speech_to_text.transcribe(
        file=audio,
        model=MODEL,
        mode=MODE
        # language_code omitted for auto detection
    )

total_elapsed = time.perf_counter() - start_time

# Display results
print("\n========== FINAL RESULT ==========")
print("Transcript:", response.transcript)

print("\n========== PERFORMANCE ==========")
print(f"Total API elapsed time: {total_elapsed:.3f} sec")

print("\n========== RESPONSE DETAILS ==========")
print("Detected language:", response.language_code)
print("Language probability:", response.language_probability)

print("\nTranscription completed successfully!")
