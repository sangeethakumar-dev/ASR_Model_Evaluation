
from datetime import date

from backend.database.mongodb import initialize_database
from backend.database.crud import (
    create_event,
    create_moi_entry,
    get_event,
    get_moi_entries
)

from backend.schemas.event import EventCreate
from backend.schemas.moi_entry import MoiEntryCreate


def main():

    print("\nStarting Moi Management database test...")

    # STEP 1: Initialize MongoDB
    connected = initialize_database()

    if not connected:
        print("Please check your MongoDB configuration.")
        return

    # STEP 2: Create a test event
    event = EventCreate(
        event_name="Test Marriage Function",
        event_type="Marriage",
        event_date=date.today(),
        venue="Thoothukudi",
        host_name="Test Host",
        contact_number="9876543210"
    )

    event_id = create_event(event)

    print("\nEvent created successfully!")
    print("Event ID:", event_id)

    # STEP 3: Create a Moi entry
    moi_entry = MoiEntryCreate(
        event_id=event_id,
        name="Sangeetha",
        place="Thoothukudi",
        amount=1000,
        nickname="Sangu",
        relation="Friend",
        transcription=(
            "Sangeetha, Thoothukudi, "
            "thousand rupees"
        ),
        stt_model="Manual"
    )

    entry_id = create_moi_entry(moi_entry)

    print("\nMoi entry created successfully!")
    print("Entry ID:", entry_id)

    # STEP 4: Retrieve the event
    saved_event = get_event(event_id)

    print("\nRetrieved Event:")
    print(saved_event)

    # STEP 5: Retrieve Moi entries
    saved_entries = get_moi_entries(event_id)

    print("\nRetrieved Moi Entries:")

    for entry in saved_entries:
        print(entry)

    print("\nAll database tests completed successfully!")


if __name__ == "__main__":
    main()
