
from datetime import datetime, timezone
import time

from backend.stt.stt_router import transcribe_with_model
from backend.extraction.llm_extractor import extract_moi_details


def current_timestamp():
    """Return the current timezone-aware timestamp."""
    return datetime.now(timezone.utc).astimezone().isoformat()


def process_moi_audio(
    audio_bytes: bytes,
    model_name: str,
    sarvam_mode: str = "codemix",
    chariot_latency: str = "balanced",
    chariot_style: str = "codemix",
    recording_started_at: str = None
):
    """
    Process recorded audio through the selected STT model
    and extract structured Moi details using Gemini.

    This function DOES NOT save anything to MongoDB.
    """

    if not audio_bytes:
        raise ValueError("No audio was provided.")

    process_started_at = current_timestamp()
    overall_start = time.perf_counter()

    # ---------------------------------------
    # 1. SPEECH-TO-TEXT
    # ---------------------------------------

    transcription_started_at = current_timestamp()
    stt_start = time.perf_counter()

    transcription = transcribe_with_model(
        model_name=model_name,
        audio_bytes=audio_bytes,
        sarvam_mode=sarvam_mode,
        chariot_latency=chariot_latency,
        chariot_style=chariot_style
    )

    stt_elapsed = time.perf_counter() - stt_start
    transcription_completed_at = current_timestamp()

    if not transcription:
        raise ValueError("STT returned an empty transcription.")

    # ---------------------------------------
    # 2. GEMINI FIELD EXTRACTION
    # ---------------------------------------

    extraction_started_at = current_timestamp()
    extraction_start = time.perf_counter()

    extracted_details = extract_moi_details(
        transcription
    )

    extraction_elapsed = time.perf_counter() - extraction_start
    extraction_completed_at = current_timestamp()

    # Convert Pydantic result to dictionary
    extracted_data = extracted_details.model_dump()

    overall_elapsed = time.perf_counter() - overall_start
    process_completed_at = current_timestamp()

    # ---------------------------------------
    # 3. RETURN RESULTS TO FRONTEND
    # ---------------------------------------

    return {
        "transcription": transcription,

        "extracted_data": extracted_data,

        "stt_model": model_name,
        "sarvam_mode": (
            sarvam_mode if model_name.lower() in
            ["sarvam", "sarvam ai", "saaras"] else None
        ),
        "chariot_latency": (
            chariot_latency if model_name.lower() in
            ["chariot", "chariot-1"] else None
        ),
        "chariot_style": (
            chariot_style if model_name.lower() in
            ["chariot", "chariot-1"] else None
        ),

        "timestamps": {
            "recording_started_at": recording_started_at,
            "processing_started_at": process_started_at,
            "transcription_started_at": transcription_started_at,
            "transcription_completed_at": transcription_completed_at,
            "extraction_started_at": extraction_started_at,
            "extraction_completed_at": extraction_completed_at,
            "processing_completed_at": process_completed_at
        },

        "performance": {
            "stt_processing_seconds": round(stt_elapsed, 3),
            "gemini_extraction_seconds": round(extraction_elapsed, 3),
            "total_processing_seconds": round(overall_elapsed, 3)
        }
    }
