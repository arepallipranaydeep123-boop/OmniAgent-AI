import json
import tempfile

from pathlib import Path
from uuid import uuid4

import streamlit as st

from unified.graph import run_unified_agent

from unified.actions import (
    launch_application,
    execute_application_plan,
    record_action
)

from unified.router import MODULES

from memory.database import initialize_database

from memory.preferences import (
    ALLOWED_KEYS,
    save_preference,
    get_all_preferences,
    delete_preference
)

from memory.history import (
    get_history,
    get_task_history
)


st.set_page_config(
    page_title="OmniAgent AI",
    page_icon="🤖",
    layout="wide"
)

initialize_database()


# -----------------------------
# SESSION STATE
# -----------------------------

defaults = {
    "unified_command": "",
    "unified_result": None,
    "unified_result_id": "",
    "unified_image": None,
    "vision_answer": "",
    "unified_executions": {},
    "unified_emails": [],
    "unified_transcript": "",
    "unified_post_image": None
}

for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value


# -----------------------------
# STYLING
# -----------------------------

st.markdown(
    """
    <style>

    .block-container {
        max-width: 1100px;
        padding-top: 2rem;
    }

    div[data-testid="stMetric"] {
        padding: 16px;
        border: 1px solid #88888840;
        border-radius: 14px;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 14px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# -----------------------------
# SIDEBAR
# -----------------------------

with st.sidebar:

    st.title("🤖 OmniAgent AI")

    section = st.radio(
        "Navigation",
        [
            "AI Assistant",
            "AI Vision",
            "Memory",
            "Task History"
        ]
    )

    st.divider()

    mode = st.radio(
        "Execution Mode",
        ["web", "android"]
    )

    selected_module = st.selectbox(
        "AI Module",
        ["auto"] + MODULES
    )

    use_memory = st.checkbox(
        "Use saved context in general chat",
        value=False
    )

    save_history = st.checkbox(
        "Save general chat locally",
        value=False
    )

    st.caption(
        "Memory context is sent to Groq "
        "only when enabled."
    )

    st.divider()

    if st.button("Clear Current Session"):

        st.session_state.clear()

        st.rerun()


# -----------------------------
# ACTION BUTTON HELPER
# -----------------------------

def approved_action(label, key, function):

    executions = st.session_state.unified_executions

    if st.button(
        label,
        key=key,
        disabled=(key in executions)
    ):

        # Prevent duplicate execution on reruns.
        executions[key] = {
            "status": "started"
        }

        try:

            executions[key] = function()

        except Exception as error:

            executions[key] = {
                "status": "error",
                "error": type(error).__name__
            }

    if key in executions:

        st.json(executions[key])


# -----------------------------
# DISPLAY SPECIALIZED RESULTS
# -----------------------------

def render_result(output):

    result = output.get("result", {})

    module = output.get("module")

    rid = st.session_state.unified_result_id

    if output.get("status") == "error":

        st.error(
            output.get(
                "error",
                result.get("error", "Module failed")
            )
        )

        return

    st.caption(f"Selected AI module: {module}")

    status = result.get("status")

    if status == "no_results":

        st.warning("No matching results found.")

        return

    # GENERAL CHAT

    if module == "chat":

        response = result.get("response", "")

        st.write(response)

        if response:

            st.download_button(
                "Download Response",
                response,
                file_name="response.txt",
                key=f"chat_download_{rid}"
            )

        if response and st.button(
            "Generate Spoken Response",
            key=f"speak_{rid}"
        ):

            from voice.text_to_speech import generate_speech

            language = (
                st.session_state.unified_transcript
            )

            language_codes = {
                "English": "en",
                "Telugu": "te",
                "Hindi": "hi"
            }

            path = Path(
                generate_speech(
                    response,
                    language_codes.get(language, "en")
                )
            )

            try:

                st.audio(
                    path.read_bytes(),
                    format="audio/mp3"
                )

            finally:

                path.unlink(missing_ok=True)

        return


    # APPLICATION CONTROL

    if module == "app_control":

        plan = result.get("plan", {})

        st.subheader("Application Task Plan")

        st.json(plan)

        if not plan.get("tasks"):

            st.info("No application tasks found.")

            return

        st.info(
            f"Review the plan. Execution mode: {mode}"
        )

        approved_action(
            "Approve & Execute Plan",
            f"execute_plan_{rid}",
            lambda: execute_application_plan(
                plan,
                mode=mode,
                approved=True
            )
        )

        return


    # OPEN APP REQUESTS

    if status == "awaiting_launch_confirmation":

        request = result.get("request", {})

        application = request.get(
            "application",
            module
        )

        if module == "shopping":

            application = request.get(
                "platform", "amazon"
            )

            if application == "both":

                application = st.selectbox(
                    "Application",
                    ["amazon", "flipkart"],
                    key=f"shop_open_{rid}"
                )

        if module == "whatsapp":

            application = "whatsapp"

        if module == "instagram":

            application = "instagram"

        approved_action(
            f"Approve & Open {application.title()}",
            f"launch_{rid}_{application}",
            lambda: launch_application(
                application,
                mode=mode,
                approved=True
            )
        )

        return


    # FOOD, MOVIES AND SHOPPING

    if module in ("food", "movies", "shopping"):

        st.warning(
            "This module uses fictional sample data. "
            "Verify actual prices and availability."
        )

        st.subheader("Matching Options")

        if module == "shopping":

            items = result.get("products", [])

        else:

            items = result.get("results", [])

        if not items:

            st.info("No matching sample options.")

            return

        st.dataframe(
            items,
            use_container_width=True,
            hide_index=True
        )

        def item_label(item):

            if module == "food":

                return (
                    f"{item['food']} - "
                    f"{item['restaurant']} - "
                    f"₹{item['estimated_total']}"
                )

            if module == "movies":

                return (
                    f"{item['movie']} - "
                    f"{item['show_time']} - "
                    f"₹{item['estimated_total']}"
                )

            return (
                f"{item['name']} - "
                f"{item['platform']} - "
                f"₹{item['price']}"
            )

        selected = st.selectbox(
            "Select Option",
            items,
            index=None,
            format_func=item_label,
            key=f"selected_item_{rid}"
        )

        if module == "shopping":

            from shopping.adapter import ShoppingAdapter

            query = result["request"]["product"]

            if query:

                adapter = ShoppingAdapter()

                st.link_button(
                    "Search Real Products on Amazon",
                    adapter.search_url("amazon", query)
                )

                st.link_button(
                    "Search Real Products on Flipkart",
                    adapter.search_url("flipkart", query)
                )

        if selected is None:

            return

        if module == "food":

            from food.order import prepare_order

            draft = prepare_order(selected)

            application = selected["platform"]

        elif module == "movies":

            from movies.booking import prepare_booking

            draft = prepare_booking(selected)

            application = "bookmyshow"

        else:

            from shopping.cart import prepare_cart

            request = result["request"]

            draft = prepare_cart(
                selected,
                quantity=request["quantity"],
                budget=request["budget"]
            )

            application = selected["platform"]

        st.subheader("Draft Preview")

        st.json(draft)

        st.info(
            "Approval opens the official application. "
            "No food, ticket or product is purchased."
        )

        approved_action(
            f"Approve & Open {application.title()}",
            f"item_open_{rid}_{selected['id']}",
            lambda: launch_application(
                application,
                mode=mode,
                approved=True
            )
        )

        return


    # INSTAGRAM

    if module == "instagram":

        content = result.get("content", {})

        caption = st.text_area(
            "Edit Caption",
            value=content.get("caption", ""),
            key=f"caption_{rid}"
        )

        hashtags = st.text_input(
            "Hashtags",
            value=" ".join(
                content.get("hashtags", [])
            ),
            key=f"hashtags_{rid}"
        )

        full_caption = (
            caption + "\n\n" + hashtags
        ).strip()

        st.download_button(
            "Download Caption",
            full_caption,
            file_name="caption.txt",
            key=f"caption_download_{rid}"
        )

        uploaded = st.file_uploader(
            "Select Instagram Photo",
            type=["jpg", "jpeg", "png", "webp"],
            key=f"insta_photo_{rid}"
        )

        if uploaded:

            st.image(uploaded, width=300)

            if st.button(
                "Prepare Image",
                key=f"prepare_photo_{rid}"
            ):

                from social.image_manager import save_image

                image = save_image(
                    uploaded.getvalue()
                )

                st.session_state.unified_post_image = (
                    image["path"]
                )

        image_path = (
            st.session_state.unified_post_image
        )

        if image_path:

            st.download_button(
                "Download Prepared Image",
                Path(image_path).read_bytes(),
                file_name="instagram_post.jpg",
                mime="image/jpeg",
                key=f"image_download_{rid}"
            )

        approved_action(
            "Open Instagram for Manual Publishing",
            f"instagram_open_{rid}",
            lambda: launch_application(
                "instagram",
                mode=mode,
                approved=True
            )
        )

        return


    # WHATSAPP

    if module == "whatsapp":

        from messaging.contacts import load_contacts

        from messaging.message import (
            prepare_message,
            confirm_message
        )

        message = st.text_area(
            "Review WhatsApp Message",
            value=result.get("content", {}).get(
                "message", ""
            ),
            key=f"message_{rid}"
        )

        contacts = load_contacts()

        matched = {
            c["phone"]
            for c in result.get("contacts", [])
        }

        contacts.sort(
            key=lambda c: c["phone"] not in matched
        )

        if not contacts:

            st.warning(
                "Add a contact in the Day 9 "
                "WhatsApp dashboard first."
            )

            return

        contact = st.selectbox(
            "Select Recipient",
            contacts,
            index=None,
            format_func=lambda c: (
                f"{c['name']} ({c['phone']})"
            ),
            key=f"contact_{rid}"
        )

        if contact and message.strip():

            st.write(
                f"Recipient: {contact['name']}"
            )

            st.write(contact["phone"])

            st.info(message)

            def open_reviewed_message():

                draft = prepare_message(
                    contact,
                    message
                )

                execution = confirm_message(
                    draft,
                    approved=True,
                    mode=mode
                )

                record_action(
                    "whatsapp",
                    "open_chat",
                    execution
                )

                return {
                    "status": execution["status"],
                    "message_sent": False
                }

            approved_action(
                "Approve & Open Reviewed Chat",
                f"whatsapp_send_{rid}",
                open_reviewed_message
            )

            st.caption(
                "You must press Send inside WhatsApp."
            )

        return


    # YOUTUBE AND GMAIL

    if module == "google":

        if status == "videos_ready":

            for video in result.get("videos", []):

                with st.container(border=True):

                    left, right = st.columns([1, 3])

                    left.image(video["thumbnail"])

                    with right:

                        st.write(video["title"])

                        st.caption(video["channel"])

                        st.link_button(
                            "Watch Video",
                            video["url"]
                        )

            return

        if status == "draft_ready":

            draft = st.text_area(
                "Review Email Draft",
                value=result["draft"],
                height=250,
                key=f"email_draft_{rid}"
            )

            st.download_button(
                "Download Email Draft",
                draft,
                file_name="email_draft.txt",
                key=f"email_download_{rid}"
            )

            st.link_button(
                "Open Gmail",
                "https://mail.google.com/"
            )

            return

        if status == "awaiting_gmail_permission":

            from google_services.graph import fetch_emails

            from google_services.gmail import GmailAgent

            from google_services.email_ai import (
                summarize_email,
                generate_reply
            )

            st.subheader("Authorized Gmail Access")

            st.json(result["request"])

            if st.button(
                "Approve & Read Gmail",
                key=f"gmail_read_{rid}"
            ):

                st.session_state.unified_emails = (
                    fetch_emails(result["request"])
                )

            emails = st.session_state.unified_emails

            if not emails:

                return

            for email in emails:

                with st.expander(email["subject"]):

                    st.write(email["sender"])

                    st.write(email["snippet"])

            selected = st.selectbox(
                "Choose Email",
                emails,
                index=None,
                format_func=lambda e: e["subject"],
                key=f"email_selection_{rid}"
            )

            if selected:

                consent = st.checkbox(
                    "Allow selected email content "
                    "to be sent to Groq.",
                    key=f"gmail_consent_{rid}_{selected['id']}"
                )

                if consent:

                    if st.button(
                        "Summarize Selected Email",
                        key=f"summary_{rid}_{selected['id']}"
                    ):

                        email = GmailAgent().get_email(
                            selected["id"]
                        )

                        st.session_state[
                            f"summary_result_{rid}_{selected['id']}"
                        ] = summarize_email(email)

                    summary = st.session_state.get(
                        f"summary_result_{rid}_{selected['id']}"
                    )

                    if summary:

                        st.write(summary)

                    instructions = st.text_area(
                        "Reply Instructions",
                        key=f"reply_text_{rid}_{selected['id']}"
                    )

                    if st.button(
                        "Generate Reply Draft",
                        disabled=not instructions.strip(),
                        key=f"reply_{rid}_{selected['id']}"
                    ):

                        email = GmailAgent().get_email(
                            selected["id"]
                        )

                        st.session_state[
                            f"reply_result_{rid}_{selected['id']}"
                        ] = generate_reply(
                            email,
                            instructions
                        )

                    reply = st.session_state.get(
                        f"reply_result_{rid}_{selected['id']}"
                    )

                    if reply:

                        st.write(reply)

                        st.download_button(
                            "Download Reply",
                            reply,
                            file_name="reply.txt",
                            key=f"reply_download_{rid}_{selected['id']}"
                        )

            return

    st.json(result)


# -----------------------------
# MAIN HEADER
# -----------------------------

st.title("OmniAgent AI")

st.caption(
    "One AI. All Your Apps. One Command."
)


# -----------------------------
# AI ASSISTANT
# -----------------------------

if section == "AI Assistant":

    st.subheader("What can I do for you?")

    with st.expander("Voice Input"):

        language = st.selectbox(
            "Speech Language",
            ["Automatic", "English", "Telugu", "Hindi"]
        )

        language_codes = {
            "Automatic": None,
            "English": "en",
            "Telugu": "te",
            "Hindi": "hi"
        }

        recording = st.audio_input(
            "Record Voice Command",
            sample_rate=16000
        )

        if recording and st.button("Transcribe Voice"):

            try:

                from voice.speech_to_text import (
                    transcribe_audio
                )

                with tempfile.TemporaryDirectory() as folder:

                    path = Path(folder) / "recording.wav"

                    path.write_bytes(
                        recording.getvalue()
                    )

                    transcription = transcribe_audio(
                        str(path),
                        language=language_codes[language]
                    )

                st.session_state.unified_command = (
                    transcription["text"]
                )

                st.session_state.unified_transcript = (
                    transcription["language_name"]
                )

            except Exception as error:

                st.error(type(error).__name__)

        if st.session_state.unified_transcript:

            st.caption(
                "Detected language: "
                + st.session_state.unified_transcript
            )


    command = st.text_area(
        "Type or review your voice command",
        key="unified_command",
        placeholder="Find chicken biryani under 300 rupees",
        height=100
    )

    if st.button(
        "Ask OmniAgent",
        type="primary",
        disabled=not command.strip()
    ):

        st.session_state.unified_result = None

        st.session_state.unified_result_id = uuid4().hex

        st.session_state.unified_executions = {}

        st.session_state.unified_emails = []

        st.session_state.unified_post_image = None

        with st.spinner("Understanding your command..."):

            st.session_state.unified_result = (
                run_unified_agent(
                    command,
                    selected_module=selected_module,
                    use_memory=use_memory,
                    save_conversation=save_history
                )
            )

    output = st.session_state.unified_result

    if output:

        st.divider()

        st.caption(
            "Processed command: "
            + output.get("command", command)
        )

        try:

            render_result(output)

        except Exception as error:

            st.error(type(error).__name__)


# -----------------------------
# AI VISION
# -----------------------------

elif section == "AI Vision":

    from vision.capture import (
        capture_android,
        capture_desktop
    )

    from vision_memory_graph import (
        run_vision_memory_agent
    )

    st.subheader("Screenshot Analysis")

    source = st.radio(
        "Image Source",
        [
            "Android Screenshot",
            "Desktop Screenshot",
            "Upload Image"
        ]
    )

    if source == "Upload Image":

        image = st.file_uploader(
            "Select Screenshot",
            type=["png", "jpg", "jpeg"]
        )

        if image and st.button("Load Screenshot"):

            if image.size > 10 * 1024 * 1024:

                st.error("Maximum size is 10 MB.")

            else:

                st.session_state.unified_image = (
                    image.getvalue()
                )

                st.session_state.vision_answer = ""

    elif st.button("Capture Screenshot"):

        try:

            path = Path(
                capture_android()
                if source == "Android Screenshot"
                else capture_desktop()
            )

            try:

                st.session_state.unified_image = (
                    path.read_bytes()
                )

                st.session_state.vision_answer = ""

            finally:

                path.unlink(missing_ok=True)

        except Exception as error:

            st.error(type(error).__name__)

    image_bytes = st.session_state.unified_image

    if image_bytes:

        st.image(image_bytes, width=350)

        question = st.text_input(
            "Question",
            value="Explain this screen."
        )

        if st.button(
            "Approve & Send Screenshot to Vision API"
        ):

            with tempfile.TemporaryDirectory() as folder:

                path = Path(folder) / "screenshot.png"

                path.write_bytes(image_bytes)

                result = run_vision_memory_agent(
                    question,
                    image_path=str(path),
                    image_approved=True,
                    save_conversation=False
                )

            st.session_state.vision_answer = (
                result.get(
                    "response",
                    result.get("error", "Analysis failed")
                )
            )

        if st.session_state.vision_answer:

            st.write(
                st.session_state.vision_answer
            )

        if st.button("Remove Screenshot"):

            st.session_state.unified_image = None

            st.session_state.vision_answer = ""

            st.rerun()


# -----------------------------
# PERSISTENT MEMORY
# -----------------------------

elif section == "Memory":

    st.subheader("User Preferences")

    key = st.selectbox(
        "Preference Key",
        sorted(ALLOWED_KEYS)
    )

    value = st.text_input("Preference Value")

    if st.button(
        "Save Preference",
        disabled=not value.strip()
    ):

        try:

            save_preference(
                key,
                value,
                approved=True
            )

            st.success("Preference saved.")

        except ValueError as error:

            st.error(str(error))

    preferences = get_all_preferences()

    if preferences:

        st.dataframe(
            preferences,
            hide_index=True,
            use_container_width=True
        )

        selected = st.selectbox(
            "Preference to Forget",
            [p["key"] for p in preferences]
        )

        if st.button("Forget Selected Preference"):

            delete_preference(selected)

            st.rerun()

    else:

        st.info("No saved preferences.")

    st.subheader("Conversation History")

    for item in get_history(limit=30):

        with st.chat_message(item["role"]):

            st.write(item["message"])

            st.caption(item["created_at"] + " UTC")


# -----------------------------
# TASK HISTORY
# -----------------------------

elif section == "Task History":

    st.subheader("Application Execution History")

    tasks = get_task_history(limit=50)

    if tasks:

        st.dataframe(
            tasks,
            hide_index=True,
            use_container_width=True
        )

    else:

        st.info("No task executions recorded.")