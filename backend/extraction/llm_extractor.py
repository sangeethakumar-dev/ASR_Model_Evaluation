
import os

import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

from backend.schemas.moi_extraction import MoiExtraction
from backend.extraction.prompts import (
    MOI_EXTRACTION_SYSTEM_PROMPT
)


# Load environment variables
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.8-flash"
)


def get_gemini_client():
    """Initialize Gemini API client with limited retries."""

    if not GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY is missing in .env"
        )

    return genai.Client(
        api_key=GEMINI_API_KEY,

        http_options=types.HttpOptions(
            timeout=20000,  # 20 seconds

            retry_options=types.HttpRetryOptions(
                attempts=1
            )
        )
    )


def extract_moi_details(
    transcription: str
) -> MoiExtraction:

    if not transcription or not transcription.strip():
        raise ValueError(
            "Transcription cannot be empty"
        )

    client = get_gemini_client()

    start_time = time.perf_counter()

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=transcription,
        config=types.GenerateContentConfig(
            system_instruction=MOI_EXTRACTION_SYSTEM_PROMPT,
            response_mime_type="application/json",
            response_schema=MoiExtraction,
            max_output_tokens=512
        )
    )

    elapsed = time.perf_counter() - start_time

    print(
        f"Gemini API response time: {elapsed:.2f} seconds"
    )

    if response.parsed is not None:

        extracted_data = MoiExtraction.model_validate(
            response.parsed
        )

    elif response.text:

        extracted_data = MoiExtraction.model_validate_json(
            response.text
        )

    else:
        raise ValueError(
            "Gemini returned an empty response"
        )

    return extracted_data
