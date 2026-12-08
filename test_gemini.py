
from backend.extraction.llm_extractor import (
    extract_moi_details
)


def main():

    transcription = (
        "Sangeetha, Thoothukudi, "
        "thousand rupees. "
        "Avanga ennoda friend."
    )

    print("\nOriginal Transcription:")
    print(transcription)

    print("\nSending transcription to Gemini...")

    try:

        result = extract_moi_details(
            transcription
        )

        print("\nExtracted Moi Details:")
        print(result.model_dump_json(indent=2))

        print("\nIndividual Fields:")

        print("Name:", result.name)
        print("Place:", result.place)
        print("Amount:", result.amount)
        print("Gift:", result.gift)
        print("Nickname:", result.nickname)
        print("Relation:", result.relation)

        print("\nGemini extraction successful!")

    except Exception as error:

        print("\nGemini extraction failed!")
        print(type(error).__name__, error)


if __name__ == "__main__":
    main()
