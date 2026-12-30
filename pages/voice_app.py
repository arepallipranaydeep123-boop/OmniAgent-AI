import streamlit as st

from uuid import uuid4

from pathlib import Path

from voice.settings import AUDIO_DIR

from voice.graph import (
    run_voice_agent,
    execute_voice_plan
)

from voice.text_to_speech import (
    generate_speech
)


st.set_page_config(

    page_title="OmniAgent Voice AI",

    page_icon="🎙️",

    layout="wide"
)


st.title("🎙️ OmniAgent Voice AI")

st.caption(
    "One AI. All Your Apps. One Voice Command."
)


defaults = {

    "voice_result": None,

    "voice_execution": None,

    "voice_response_audio": None,

    "voice_executed": False
}


for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value


st.sidebar.header("Voice Settings")


language_options = {

    "Automatic": None,

    "English": "en",

    "Telugu": "te",

    "Hindi": "hi"
}


selected_language = st.sidebar.selectbox(

    "Speech Language",

    list(language_options.keys())
)


mode = st.sidebar.radio(

    "Execution Mode",

    ["web", "android"]
)


enable_voice = st.sidebar.checkbox(

    "Enable online spoken responses",

    value=False
)


st.sidebar.caption(
    "Whisper transcription runs locally. "
    "Transcribed commands are sent to Groq. "
    "Online speech sends response text "
    "to the speech service."
)


st.subheader("Speak your command")


audio = st.audio_input(

    "Record your voice",

    sample_rate=16000
)


if audio is not None:

    st.audio(audio)


    if st.button(

        "Process Voice Command",

        type="primary"
    ):

        for key, value in defaults.items():

            st.session_state[key] = value

        path = AUDIO_DIR / (

            f"web_recording_{uuid4().hex}.wav"
        )

        try:

            path.write_bytes(
                audio.getvalue()
            )

            with st.spinner(

                "Listening and understanding..."
            ):

                result = run_voice_agent(

                    str(path),

                    language_options[
                        selected_language
                    ]
                )

                st.session_state.voice_result = (
                    result
                )

        finally:

            path.unlink(missing_ok=True)


result = st.session_state.voice_result


if result:

    if result["status"] == "error":

        st.error(
            result["error"]
        )

    elif result["status"] == (
        "no_speech_detected"
    ):

        st.warning(
            "No speech detected. Try again."
        )

    else:

        left, right = st.columns(2)

        with left:

            st.metric(

                "Detected Language",

                result.get(
                    "language", "Unknown"
                ).upper()
            )

        with right:

            st.metric(

                "Status",

                result["status"]
            )


        st.subheader("Recognized Command")

        st.write(
            result.get("transcript", "")
        )


        st.subheader("OmniAgent Response")

        response = result.get(
            "response", ""
        )

        st.write(response)


        if enable_voice and response:

            if st.button("Generate Voice Response"):

                try:

                    audio_path = generate_speech(

                        response,

                        result.get(
                            "language", "en"
                        )
                    )

                    st.session_state.voice_response_audio = (
                        Path(audio_path).read_bytes()
                    )

                    Path(audio_path).unlink(
                        missing_ok=True
                    )

                except Exception as error:

                    st.error(str(error))


        if st.session_state.voice_response_audio:

            st.audio(

                st.session_state.voice_response_audio,

                format="audio/mp3"
            )


        if result["status"] == (
            "awaiting_confirmation"
        ):

            st.divider()

            st.subheader("Application Task Plan")

            plan = result["plan"]

            st.write(
                plan.get("summary", "")
            )


            for task in plan.get("tasks", []):

                with st.expander(

                    f"{task['application']} — "
                    f"{task['action']}",

                    expanded=True
                ):

                    st.json(task)


            st.info(
                f"Execution mode: {mode}"
            )


            approved = st.checkbox(

                "I reviewed the command "
                "and approve execution."
            )


            left, right = st.columns(2)


            with left:

                if st.button(

                    "Approve & Execute",

                    disabled=(

                        not approved

                        or st.session_state.voice_executed
                    ),

                    type="primary"
                ):

                    st.session_state.voice_executed = True

                    try:

                        execution = execute_voice_plan(

                            plan,

                            approved=True,

                            mode=mode
                        )

                        st.session_state.voice_execution = (
                            execution
                        )

                    except Exception as error:

                        st.error(str(error))


            with right:

                if st.button(

                    "Cancel Command",

                    disabled=(
                        st.session_state.voice_executed
                    )
                ):

                    st.session_state.voice_executed = True

                    st.session_state.voice_execution = {

                        "status": "cancelled"
                    }

                    st.rerun()


execution = st.session_state.voice_execution


if execution:

    st.subheader("Execution Results")

    st.json(execution)


if st.sidebar.button("Clear Session"):

    for key, value in defaults.items():

        st.session_state[key] = value

    st.rerun()