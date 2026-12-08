
import streamlit as st
import os
import uuid

from pathlib import Path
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

from datetime import datetime, date, timezone
import time

from backend.services.audio_service import process_moi_audio

from concurrent.futures import ThreadPoolExecutor

# --------------------------------------------------
# BACKGROUND AUDIO PROCESSING
# --------------------------------------------------

AUDIO_EXECUTOR = ThreadPoolExecutor(max_workers=2)

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Moi Management",
    page_icon="📒",
    layout="wide"
)

# --------------------------------------------------
# MOI FORM STATE
# --------------------------------------------------

if "show_moi_form" not in st.session_state:
    st.session_state.show_moi_form = False

# Clear previous form values before widgets are created
if st.session_state.pop("_clear_moi_form", False):

    keys_to_clear = [
    # Contributor details
    "moi_name",
    "moi_place",
    "moi_amount",
    "moi_gift",
    "moi_nickname",
    "moi_relation",

    # Transcription and processing details
    "moi_transcription",
    "moi_stt_model",
    "moi_processing_started_at",
    "moi_processing_seconds",
    "moi_performance",

    # Audio and camera widgets
    "moi_audio_input",
    "moi_camera_input",

    # STT model configurations
    "selected_stt_model",
    "selected_sarvam_mode",
    "selected_chariot_latency",
    "selected_chariot_style",

    # Background processing
    "moi_audio_future",
    "moi_audio_result_loaded",
    "moi_audio_error",
    "moi_audio_status",
]

    for key in keys_to_clear:
        st.session_state.pop(key, None)


st.markdown("""
<style>
    .block-container {
        max-width: 1100px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    .st-key-moi_card {
        max-width: 620px;
        margin: 20px auto;
        padding: 28px;
        border-radius: 18px;
        border: 1px solid #dedede;
        box-shadow: 0 8px 25px rgba(0,0,0,0.10);
        background-color: var(--secondary-background-color);
    }

    .st-key-moi_card button {
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)


st.title("📒 Moi Management System")
st.caption("Manage event details and contributions in one place.")

st.divider()


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "selected_event_id" not in st.session_state:
    st.session_state.selected_event_id = None


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

#@st.cache_resource
def connect_database():
    return initialize_database()


# --------------------------------------------------
# IMAGE STORAGE
# --------------------------------------------------

IMAGE_FOLDER = Path("media/moi_images")
IMAGE_FOLDER.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# STAGE 1: CREATE EVENT
# --------------------------------------------------

if not st.session_state.selected_event_id:

    st.header("1. Create New Event")

    with st.form("event_form"):

        event_name = st.text_input("Event Name")

        event_type = st.selectbox(
            "Event Type",
            [
                "Marriage",
                "Birthday",
                "Reception",
                "Engagement",
                "Housewarming",
                "Other"
            ]
        )

        col1, col2 = st.columns(2)

        with col1:
            event_date = st.date_input(
                "Event Date",
                value=date.today()
            )

        with col2:
            venue = st.text_input("Venue")

        host_name = st.text_input("Host Name")

        contact_number = st.text_input(
            "Contact Number (Optional)"
        )

        create_button = st.form_submit_button(
            "Create Event",
            type="primary",
            use_container_width=True
        )

    if create_button:

        try:
            if not event_name.strip():
                st.error("Please enter the event name.")

            elif not venue.strip():
                st.error("Please enter the venue.")

            elif not host_name.strip():
                st.error("Please enter the host name.")

            else:
                if not connect_database():
                    st.error(
                        "Unable to connect to MongoDB. "
                        "Please check your database configuration."
                    )
                else:
                    event = EventCreate(
                        event_name=event_name,
                        event_type=event_type,
                        event_date=event_date,
                        venue=venue,
                        host_name=host_name,
                        contact_number=contact_number or None
                    )

                    event_id = create_event(event)

                    st.session_state.selected_event_id = event_id

                    st.success("Event created successfully!")

                    st.rerun()

        except Exception as error:
            st.error(f"Event creation failed: {error}")


# --------------------------------------------------
# STAGE 2: MOI CONTRIBUTION FORM
# --------------------------------------------------

else:

    event_id = st.session_state.selected_event_id

    try:
        event = get_event(event_id)

        if event is None:
            st.error("Selected event could not be found.")
            st.session_state.selected_event_id = None
            st.stop()

        st.header("2. Event Dashboard")

        st.subheader(event["event_name"])

        col1, col2, col3 = st.columns(3)

        col1.metric("Event Type", event["event_type"])
        col2.metric("Host", event["host_name"])
        col3.metric("Venue", event["venue"])

        st.caption(
            f"Event Date: {event['event_date']}"
        )

        if st.button("Create Another Event"):
            st.session_state.selected_event_id = None
            st.rerun()

        st.divider()

        # --------------------------------------------------
        # STAGE 3: ADD MORE ENTRY BUTTON
        # --------------------------------------------------

        if not st.session_state.show_moi_form:

            st.write("")

            col1, col2, col3 = st.columns([1, 2, 1])

            with col2:

                if st.button(
                    "＋ Add More Entry",
                    type="primary",
                    use_container_width=True,
                    key="open_moi_form"
                ):
                    st.session_state.show_moi_form = True
                    st.rerun()


        # --------------------------------------------------
        # STAGE 4: DISPLAY MOI FORM
        # --------------------------------------------------

        if st.session_state.show_moi_form:

            with st.container(key="moi_card"):

                st.title("My Entry")

                st.caption(
                    "Record contributor details and save Moi contributions."
                )

                st.divider()

                # YOUR EXISTING MOI FORM CODE STARTS HERE

                # Initialize form state
                default_fields = {
                    "moi_name": "",
                    "moi_place": "",
                    "moi_amount": 0.0,
                    "moi_gift": "",
                    "moi_nickname": "",
                    "moi_relation": "",
                    "moi_transcription": "",
                    "moi_stt_model": "",
                    "moi_processing_started_at": None,
                    "moi_processing_seconds": None,
                }

                for key, value in default_fields.items():
                    if key not in st.session_state:
                        st.session_state[key] = value


                # --------------------------------------------------
                # 1. SELECT STT MODEL AND CONFIGURATION
                # --------------------------------------------------

                st.subheader("1. Speech-to-Text Settings")

                model_name = st.selectbox(
                    "Select STT Model",
                    ["Sarvam AI", "Chariot", "Whisper"],
                    key="selected_stt_model"
                )

                sarvam_mode = "codemix"
                chariot_latency = "balanced"
                chariot_style = "codemix"

                if model_name == "Sarvam AI":

                    sarvam_mode = st.selectbox(
                        "Select Sarvam Mode",
                        ["codemix", "translit", "transcribe", "translate"],
                        format_func=lambda x: x.capitalize(),
                        key="selected_sarvam_mode"
                    )

                elif model_name == "Chariot":

                    col1, col2 = st.columns(2)

                    with col1:
                        chariot_latency = st.selectbox(
                            "Latency Mode",
                            ["balanced", "high_accuracy"],
                            format_func=lambda x: (
                                "High Accuracy" if x == "high_accuracy"
                                else "Balanced"
                            ),
                            key="selected_chariot_latency"
                        )

                    with col2:
                        chariot_style = st.selectbox(
                            "Writing Style",
                            ["codemix", "native"],
                            format_func=lambda x: x.capitalize(),
                            key="selected_chariot_style"
                        )

                else:
                    st.info("Whisper Large V3 will use the configured Tamil transcription prompt.")


                st.divider()

                
                # --------------------------------------------------
                # 2. AUDIO RECORDING AND GEMINI EXTRACTION
                # --------------------------------------------------

                st.subheader("2. Record Contributor Details")

                st.write(
                    "Record the contributor's details and click Process Audio. "
                    "You can capture the image while processing continues."
                )

                # Only ONE audio input widget
                audio_file = st.audio_input(
                    "Record Moi Details",
                    key="moi_audio_input"
                )

                if audio_file is not None:

                    if st.button(
                        "Process Audio and Fill Form",
                        type="primary",
                        key="process_moi_audio"
                    ):

                        try:
                            audio_bytes = audio_file.getvalue()

                            processing_started_at = datetime.now(
                                timezone.utc
                            ).astimezone()

                            future = AUDIO_EXECUTOR.submit(
                                process_moi_audio,
                                audio_bytes=audio_bytes,
                                model_name=model_name,
                                sarvam_mode=sarvam_mode,
                                chariot_latency=chariot_latency,
                                chariot_style=chariot_style,
                                recording_started_at=processing_started_at.isoformat()
                            )

                            st.session_state["moi_audio_future"] = future
                            st.session_state["moi_audio_result_loaded"] = False
                            st.session_state["moi_audio_error"] = None
                            st.session_state["moi_processing_started_at"] = (
                                processing_started_at.isoformat()
                            )
                            st.session_state["moi_audio_status"] = "processing"

                            st.success(
                                "Audio processing started! You can capture the image now."
                            )

                        except Exception as error:
                            st.error(f"Unable to start audio processing: {error}")


                # --------------------------------------------------
                # BACKGROUND PROCESSING MONITOR
                # --------------------------------------------------

                @st.fragment(run_every="1s")
                def monitor_audio_processing():

                    future = st.session_state.get("moi_audio_future")

                    if future is None:
                        return

                    if not future.done():

                        st.info(
                            "⏳ STT transcription and Gemini extraction are processing "
                            "in the background. You can capture the contributor image."
                        )

                    elif not st.session_state.get("moi_audio_result_loaded", False):

                        try:
                            result = future.result()
                            extracted = result["extracted_data"]

                            st.session_state["moi_name"] = (
                                extracted.get("name") or ""
                            )

                            st.session_state["moi_place"] = (
                                extracted.get("place") or ""
                            )

                            st.session_state["moi_amount"] = (
                                float(extracted["amount"])
                                if extracted.get("amount") is not None
                                else 0.0
                            )

                            st.session_state["moi_gift"] = (
                                extracted.get("gift") or ""
                            )

                            st.session_state["moi_nickname"] = (
                                extracted.get("nickname") or ""
                            )

                            st.session_state["moi_relation"] = (
                                extracted.get("relation") or ""
                            )

                            st.session_state["moi_transcription"] = (
                                result["transcription"]
                            )

                            st.session_state["moi_stt_model"] = model_name

                            st.session_state["moi_performance"] = (
                                result["performance"]
                            )

                            st.session_state["moi_audio_status"] = "completed"

                        except Exception as error:

                            st.session_state["moi_audio_error"] = (
                                f"{type(error).__name__}: {error}"
                            )

                            st.session_state["moi_audio_status"] = "failed"

                        finally:
                            st.session_state["moi_audio_result_loaded"] = True

                        st.rerun(scope="app")

                    elif st.session_state.get("moi_audio_status") == "completed":

                        st.success(
                            "Audio transcription and Gemini extraction completed!"
                        )

                    elif st.session_state.get("moi_audio_status") == "failed":

                        st.error(
                            "Audio processing failed: "
                            + str(st.session_state.get("moi_audio_error"))
                        )


                monitor_audio_processing()



                # Show transcription for verification
                if st.session_state["moi_transcription"]:

                    with st.expander("View original transcription"):
                        st.write(st.session_state["moi_transcription"])

                    performance = st.session_state.get(
                        "moi_performance", {}
                    )

                    if performance:
                        col1, col2, col3 = st.columns(3)

                        col1.metric(
                            "STT Time",
                            f"{performance.get('stt_processing_seconds', 0):.2f} s"
                        )

                        col2.metric(
                            "Gemini Time",
                            f"{performance.get('gemini_extraction_seconds', 0):.2f} s"
                        )

                        col3.metric(
                            "Total Processing",
                            f"{performance.get('total_processing_seconds', 0):.2f} s"
                        )


                st.divider()


                # --------------------------------------------------
                # 3. CAMERA CAPTURE
                # --------------------------------------------------

                st.subheader("3. Capture Contributor Image")

                st.write(
                    "Click the camera button to open your device camera. "
                    "Take the photograph and confirm it."
                )

                camera_photo = st.camera_input(
                    "Open Camera and Capture Image",
                    key="moi_camera_input"
                )

                if camera_photo is not None:
                    st.success("Image captured successfully!")
                    st.image(
                        camera_photo,
                        caption="Captured contributor image",
                        width=300
                    )


                st.divider()


                # --------------------------------------------------
                # 4. REVIEW AND EDIT EXTRACTED DETAILS
                # --------------------------------------------------

                st.subheader("4. Review and Edit Moi Details")

                st.info(
                    "Check the extracted information and correct any mistakes "
                    "before saving."
                )

                with st.form("moi_review_form"):

                    col1, col2 = st.columns(2)

                    with col1:

                        name = st.text_input(
                            "Contributor Name *",
                            key="moi_name"
                        )

                        place = st.text_input(
                            "Place",
                            key="moi_place"
                        )

                        amount = st.number_input(
                            "Amount (₹)",
                            min_value=0.0,
                            step=100.0,
                            key="moi_amount"
                        )

                    with col2:

                        relation = st.text_input(
                            "Relationship with Host",
                            key="moi_relation"
                        )

                        nickname = st.text_input(
                            "Nickname / Pet Name",
                            key="moi_nickname"
                        )

                        gift = st.text_input(
                            "Gift Item (Optional)",
                            key="moi_gift"
                        )

                    save_button = st.form_submit_button(
                        "Save Moi Entry",
                        type="primary",
                        use_container_width=True
                    )


                # --------------------------------------------------
                # 5. SAVE VERIFIED ENTRY TO MONGODB
                # --------------------------------------------------

                if save_button:

                    save_clicked_at = datetime.now(
                        timezone.utc
                    ).astimezone()

                    if not name.strip():

                        st.error("Contributor name is required.")

                    elif amount == 0 and not gift.strip():

                        st.error(
                            "Please enter a cash amount or a gift item."
                        )

                    elif camera_photo is None:

                        st.error(
                            "Please capture the contributor image before saving."
                        )

                    else:

                        try:

                            save_start = time.perf_counter()

                            # Save image locally only after user clicks Save
                            extension = ".jpg"

                            filename = f"{uuid.uuid4().hex}{extension}"

                            full_path = IMAGE_FOLDER / filename

                            with open(full_path, "wb") as image_file:
                                image_file.write(camera_photo.getvalue())

                            image_path = str(full_path)

                            moi_entry = MoiEntryCreate(
                                event_id=event_id,
                                name=name.strip(),
                                place=place.strip() or None,
                                amount=amount if amount > 0 else None,
                                gift=gift.strip() or None,
                                nickname=nickname.strip() or None,
                                relation=relation.strip() or None,
                                image_path=image_path,
                                transcription=(
                                    st.session_state["moi_transcription"] or None
                                ),
                                stt_model=(
                                    st.session_state["moi_stt_model"] or "Manual"
                                )
                            )

                            # This is the only MongoDB insertion point
                            entry_id = create_moi_entry(moi_entry)

                            saved_at = datetime.now(
                                timezone.utc
                            ).astimezone()

                            save_elapsed = time.perf_counter() - save_start

                            st.success(
                                f"Moi contribution saved successfully! Entry ID: {entry_id}"
                            )

                            st.write(
                                "**Save clicked at:**",
                                save_clicked_at.isoformat(timespec="milliseconds")
                            )

                            st.write(
                                "**MongoDB save confirmed at:**",
                                saved_at.isoformat(timespec="milliseconds")
                            )

                            st.write(
                                "**Database save time:**",
                                f"{save_elapsed:.3f} seconds"
                            )

                            processing_started = st.session_state.get(
                                "moi_processing_started_at"
                            )

                            if processing_started:

                                started = datetime.fromisoformat(
                                    processing_started
                                )

                                total_elapsed = (
                                    saved_at - started
                                ).total_seconds()

                                st.metric(
                                    "Time from processing start to successful save",
                                    f"{total_elapsed:.2f} seconds"
                                )

                            else:
                                st.info(
                                    "This entry was saved without voice processing."
                                )

                            # Close the form after successful MongoDB insertion
                            st.session_state["_clear_moi_form"] = True
                            st.session_state.show_moi_form = False

                            st.session_state["moi_saved_notice"] = (
                                "Moi contribution saved successfully!"
                            )

                            st.rerun()

                        except Exception as error:

                            st.error(
                                f"Unable to save Moi contribution: "
                                f"{type(error).__name__}: {error}"
                            )

        # ------------------------------------------
        # SHOW SUCCESS MESSAGE AFTER FORM CLOSES
        # ------------------------------------------

        if st.session_state.get("moi_saved_notice"):

            st.success(st.session_state["moi_saved_notice"])

            st.session_state.pop("moi_saved_notice", None)

        # ------------------------------------------
        # DISPLAY SAVED MOI CONTRIBUTIONS
        # ------------------------------------------

        st.divider()

        st.header("4. Saved Moi Contributions")

        entries = get_moi_entries(event_id)

        if entries:

            # Calculate total cash contributions
            total_amount = sum(
                entry.get("amount") or 0
                for entry in entries
            )

            # Count contributors who gave gifts
            total_gifts = sum(
                1 for entry in entries
                if entry.get("gift") and entry.get("gift").strip()
            )

            # Display contribution summary
            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Total Contributors",
                len(entries)
            )

            col2.metric(
                "Total Cash Contributions",
                f"₹{total_amount:,.2f}"
            )

            col3.metric(
                "Total Gifts Received",
                total_gifts
            )

            for index, entry in enumerate(entries, start=1):

                contributor_name = entry.get("name", "Unknown")
                amount = entry.get("amount") or 0
                gift = entry.get("gift") or "No gift"

                with st.expander(
                    f"{index}. {contributor_name} "
                    f"- ₹{amount:,.2f} "
                    f"| Gift: {gift}"
                ):

                    st.write(
                        "**Place:**",
                        entry.get("place") or "-"
                    )

                    st.write(
                        "**Amount:**",
                        f"₹{entry.get('amount') or 0:,.2f}"
                    )

                    st.write(
                        "**Gift:**",
                        entry.get("gift") or "-"
                    )

                    st.write(
                        "**Nickname:**",
                        entry.get("nickname") or "-"
                    )

                    st.write(
                        "**Relationship:**",
                        entry.get("relation") or "-"
                    )

                    if entry.get("image_path"):
                        image_file = Path(entry["image_path"])

                        if image_file.exists():
                            st.image(
                                str(image_file),
                                width=200
                            )

        else:
            st.info(
                "No Moi contributions have been added to this event yet."
            )

    except Exception as error:
        st.error(f"Unable to load event details: {error}")
