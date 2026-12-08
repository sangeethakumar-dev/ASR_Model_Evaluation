
import os

from dotenv import load_dotenv
from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError


# Load environment variables from project root
load_dotenv()


MONGODB_URI = os.getenv("MONGODB_URI")
MONGODB_DATABASE = os.getenv(
    "MONGODB_DATABASE",
    "moi_management"
)


# Global MongoDB client
_client = None


def get_client():
    """Create MongoDB client only once."""

    global _client

    if _client is None:

        if not MONGODB_URI:
            raise ValueError(
                "MONGODB_URI is missing in .env file"
            )

        _client = MongoClient(
            MONGODB_URI,
            serverSelectionTimeoutMS=10000
        )

    return _client


def get_database():
    """Return the application database."""

    client = get_client()

    return client[MONGODB_DATABASE]


def get_collections():
    """Return application collections."""

    db = get_database()

    return {
        "events": db["events"],
        "moi_entries": db["moi_entries"]
    }


def initialize_database():
    """Test connection and create useful indexes."""

    try:
        client = get_client()

        # Verify MongoDB connection
        client.admin.command("ping")

        db = get_database()

        events = db["events"]
        moi_entries = db["moi_entries"]

        # Event indexes
        events.create_index(
            [("event_date", ASCENDING)]
        )

        events.create_index(
            [("event_name", ASCENDING)]
        )

        # Moi entry indexes
        moi_entries.create_index(
            [("event_id", ASCENDING)]
        )

        moi_entries.create_index(
            [
                ("event_id", ASCENDING),
                ("created_at", DESCENDING)
            ]
        )

        moi_entries.create_index(
            [
                ("event_id", ASCENDING),
                ("name", ASCENDING)
            ]
        )

        print("MongoDB connected successfully!")
        print(f"Database: {MONGODB_DATABASE}")
        print("Collections initialized:")
        print("- events")
        print("- moi_entries")

        return True

    except (ConnectionFailure, ServerSelectionTimeoutError) as error:

        print("MongoDB connection failed!")
        print(error)

        return False


def close_connection():
    """Close MongoDB connection."""

    global _client

    if _client is not None:
        _client.close()
        _client = None

        print("MongoDB connection closed.")
