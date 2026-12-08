
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class MoiExtraction(BaseModel):
    """
    Structured information extracted from
    Tamil, English or Tanglish transcription.

    IMPORTANT:
    Preserve the original script and language
    used in the supplied STT transcription.
    """

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    name: Optional[str] = Field(
        default=None,
        description=(
            "Contributor name extracted from the transcription. "
            "Preserve the exact original script and language. "
            "If written in Tamil script, return Tamil script. "
            "If written in English, return English. "
            "Do not transliterate or translate."
        )
    )

    place: Optional[str] = Field(
        default=None,
        description=(
            "Contributor's hometown, city or location. "
            "Preserve the exact script used in the STT transcription. "
            "Do not convert Tamil place names into Tanglish "
            "or English, or vice versa."
        )
    )

    amount: Optional[float] = Field(
        default=None,
        ge=0,
        description=(
            "Money contribution in Indian Rupees. "
            "Return the amount as a numeric value. "
            "Convert spoken number expressions into numbers."
        )
    )

    gift: Optional[str] = Field(
        default=None,
        description=(
            "Gift item given instead of or along with money. "
            "Preserve the original language and script of every word. "
            "For mixed-language values, preserve the mixed script. "
            "Do not translate, transliterate or rewrite."
        )
    )

    nickname: Optional[str] = Field(
        default=None,
        description=(
            "Pet name or commonly used nickname. "
            "Preserve its original script and spelling "
            "exactly as represented in the transcription."
        )
    )

    relation: Optional[str] = Field(
        default=None,
        description=(
            "Relationship with the event host. "
            "Preserve the original script used in the transcription. "
            "For example, if the transcription contains "
            "'பெரியம்மா', return 'பெரியம்மா', not 'Periyamma'. "
            "If it contains 'சித்தி', return 'சித்தி', not 'Chithi'. "
            "Do not translate or transliterate relationship terms."
        )
    )
