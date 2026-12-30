import streamlit as st

from pathlib import Path

from uuid import uuid4

from vision.capture import (

    capture_android,

    capture_desktop,

    SCREENSHOT_DIR
)

from memory.database import initialize_database

from memory.preferences import (

    ALLOWED_KEYS,

    save_preference,

    get_all_preferences,

    delete_preference
)

from memory.history import (

    get_history,

    search_history,

    get_task_history,

    clear_history,

    clear_all_memory
)

from vision_memory_graph import (
    run_vision_memory_agent
)


st.set_page_config(

    page_title="OmniAgent Vision & Memory",

    page_icon="🧠",

    layout="wide"
)


initialize_database()


st.title("🧠 OmniAgent Vision & Memory")

st.caption(
    "See. Understand. Remember."
)


defaults = {

    "vision_image": None,

    "vision_result": None,

    "memory_response": None
}


for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value


st.sidebar.header("Privacy Settings")


use_memory = st.sidebar.checkbox(

    "Send saved context to Groq",

    value=False
)


save_conversation = st.sidebar.checkbox(

    "Save conversations locally",

    value=False
)


vision_tab, chat_tab, preferences_tab, history_tab, tasks_tab = st.tabs([

    "AI Vision",

    "Memory Chat",

    "Preferences",

    "Conversation History",

    "Task History"
])


# ---------------------------
# AI VISION
# ---------------------------

with vision_tab:

    st.subheader("Screenshot Analysis")

    source = st.radio(

        "Select image source",

        [

            "Android Screenshot",

            "Laptop Screenshot",

            "Upload Image"
        ]
    )


    def replace_image(path):

        old_path = st.session_state.vision_image

        if old_path:

            Path(old_path).unlink(
                missing_ok=True
            )

        st.session_state.vision_image = path

        st.session_state.vision_result = None


    if source == "Android Screenshot":

        if st.button("Capture Android Screen"):

            try:

                replace_image(
                    capture_android()
                )

            except Exception as error:

                st.error(str(error))


    elif source == "Laptop Screenshot":

        if st.button("Capture Laptop Screen"):

            try:

                replace_image(
                    capture_desktop()
                )

            except Exception as error:

                st.error(str(error))


    else:

        uploaded = st.file_uploader(

            "Upload screenshot",

            type=["png", "jpg", "jpeg"]
        )

        if uploaded and st.button(
            "Load Image"
        ):

            if uploaded.size > 10 * 1024 * 1024:

                st.error(
                    "Maximum upload size is 10 MB."
                )

            else:

                path = SCREENSHOT_DIR / (

                    f"upload_{uuid4().hex}.png"
                )

                path.write_bytes(
                    uploaded.getvalue()
                )

                replace_image(str(path))


    image_path = st.session_state.vision_image


    if image_path:

        st.image(

            image_path,

            caption="Screenshot Preview",

            width=350
        )

        question = st.text_input(

            "Ask about this screenshot",

            value="Explain this screen."
        )

        approved = st.checkbox(

            "I reviewed this screenshot and "
            "allow sending it to Groq.",

            key=f"approval_{image_path}"
        )


        if st.button(

            "Analyze Screenshot",

            disabled=not approved,

            type="primary"
        ):

            with st.spinner(
                "Analyzing screenshot..."
            ):

                st.session_state.vision_result = (
                    run_vision_memory_agent(

                        question,

                        image_path=image_path,

                        image_approved=True,

                        save_conversation=False
                    )
                )


        if st.button("Remove Screenshot"):

            replace_image(None)

            st.rerun()


    result = st.session_state.vision_result


    if result:

        if result["status"] == "error":

            st.error(result["error"])

        else:

            st.subheader("AI Vision Analysis")

            st.write(result["response"])


# ---------------------------
# MEMORY CHAT
# ---------------------------

with chat_tab:

    st.subheader("Personalized AI Assistant")

    command = st.text_area(

        "Enter your message",

        placeholder=(
            "What is my preferred language?"
        )
    )


    if st.button(

        "Ask OmniAgent",

        type="primary"
    ):

        with st.spinner("Thinking..."):

            st.session_state.memory_response = (
                run_vision_memory_agent(

                    command,

                    use_memory=use_memory,

                    save_conversation=save_conversation
                )
            )


    result = st.session_state.memory_response


    if result:

        if result["status"] == "error":

            st.error(result["error"])

        else:

            st.write(result["response"])


# ---------------------------
# USER PREFERENCES
# ---------------------------

with preferences_tab:

    st.subheader("Manage User Preferences")

    key = st.selectbox(

        "Preference",

        sorted(ALLOWED_KEYS)
    )

    value = st.text_input(

        "Preference Value"
    )

    approved = st.checkbox(

        "Save this preference permanently "
        "on this laptop."
    )


    if st.button(

        "Save Preference",

        disabled=not approved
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

            use_container_width=True,

            hide_index=True
        )

        selected = st.selectbox(

            "Select preference to delete",

            [
                item["key"]
                for item in preferences
            ]
        )

        if st.button("Forget Selected Preference"):

            delete_preference(selected)

            st.rerun()

    else:

        st.info("No saved preferences.")


# ---------------------------
# CONVERSATION HISTORY
# ---------------------------

with history_tab:

    st.subheader("Conversation History")

    query = st.text_input(

        "Search saved conversations"
    )

    if query.strip():

        history = search_history(query)

    else:

        history = get_history(limit=50)


    for message in history:

        with st.chat_message(
            message["role"]
        ):

            st.write(message["message"])

            st.caption(
                message["created_at"] + " UTC"
            )


    if not history:

        st.info("No saved conversations.")


    confirm_clear = st.checkbox(

        "Confirm deletion of conversation history"
    )


    if st.button(

        "Clear Conversation History",

        disabled=not confirm_clear
    ):

        clear_history()

        st.rerun()


# ---------------------------
# TASK HISTORY
# ---------------------------

with tasks_tab:

    st.subheader("Task Execution History")

    tasks = get_task_history(limit=50)

    if tasks:

        st.dataframe(

            tasks,

            use_container_width=True,

            hide_index=True
        )

    else:

        st.info("No recorded tasks.")


# ---------------------------
# CLEAR MEMORY
# ---------------------------

st.sidebar.divider()


confirm_all = st.sidebar.checkbox(

    "Confirm deletion of all saved memory"
)


if st.sidebar.button(

    "Delete All Memory",

    disabled=not confirm_all
):

    clear_all_memory()

    path = st.session_state.vision_image

    if path:

        Path(path).unlink(
            missing_ok=True
        )

    for key, value in defaults.items():

        st.session_state[key] = value

    st.rerun()