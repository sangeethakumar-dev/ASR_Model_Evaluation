
from datetime import datetime, timezone

from bson import ObjectId

from backend.database.mongodb import get_collections
from backend.schemas.event import EventCreate
from backend.schemas.moi_entry import MoiEntryCreate


def create_event(event: EventCreate):
    """Insert a new event into MongoDB."""

    collections = get_collections()

    event_data = event.model_dump()

    # Store date in ISO format
    event_data["event_date"] = (
        event_data["event_date"].isoformat()
    )

    event_data["created_at"] = datetime.now(timezone.utc)

    result = collections["events"].insert_one(
        event_data
    )

    return str(result.inserted_id)


def get_event(event_id: str):
    """Retrieve an event using its MongoDB ID."""

    if not ObjectId.is_valid(event_id):
        return None

    collections = get_collections()

    event = collections["events"].find_one(
        {"_id": ObjectId(event_id)}
    )

    if event:
        event["_id"] = str(event["_id"])

    return event


def get_all_events():
    """Retrieve all registered events."""

    collections = get_collections()

    events = collections["events"].find().sort(
        "created_at", -1
    )

    result = []

    for event in events:
        event["_id"] = str(event["_id"])
        result.append(event)

    return result


def create_moi_entry(entry: MoiEntryCreate):
    """Insert a Moi contribution into MongoDB."""

    collections = get_collections()

    # Check whether the event exists
    event = collections["events"].find_one(
        {"_id": ObjectId(entry.event_id)}
    )

    if event is None:
        raise ValueError("Registered event not found")

    entry_data = entry.model_dump(
        exclude_none=True
    )

    # Convert event ID to MongoDB ObjectId
    entry_data["event_id"] = ObjectId(
        entry.event_id
    )

    entry_data["created_at"] = datetime.now(
        timezone.utc
    )

    result = collections["moi_entries"].insert_one(
        entry_data
    )

    return str(result.inserted_id)


def get_moi_entries(event_id: str):
    """Retrieve all Moi entries for one event."""

    if not ObjectId.is_valid(event_id):
        raise ValueError("Invalid event ID")

    collections = get_collections()

    entries = collections["moi_entries"].find(
        {"event_id": ObjectId(event_id)}
    ).sort("created_at", -1)

    result = []

    for entry in entries:

        entry["_id"] = str(entry["_id"])
        entry["event_id"] = str(entry["event_id"])

        result.append(entry)

    return result
