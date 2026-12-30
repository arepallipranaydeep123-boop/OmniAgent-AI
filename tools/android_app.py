import streamlit as st

from agent.multi_planner import create_multi_plan
from agent.execution_graph import run_execution


st.set_page_config(
    page_title="OmniAgent AI",
    page_icon="📱",
    layout="wide"
)

st.title("📱 OmniAgent AI")

st.caption("One AI. All Your Apps. One Command.")

st.sidebar.header("Execution Settings")

mode = st.sidebar.selectbox(
    "Select execution mode",
    ["android", "web"]
)

if "plan" not in st.session_state:
    st.session_state.plan = None

if "results" not in st.session_state:
    st.session_state.results = []

if "executed" not in st.session_state:
    st.session_state.executed = False

command = st.text_input(
    "Enter your command",
    placeholder="Open Instagram on my phone"
)

if st.button("Generate Plan"):

    if command.strip():

        try:

            with st.spinner("AI is planning..."):

                st.session_state.plan = create_multi_plan(
                    command
                )

                st.session_state.results = []

                st.session_state.executed = False

        except Exception as error:

            st.error(str(error))

    else:

        st.warning("Enter a command")


if st.session_state.plan:

    st.subheader("Generated Task Plan")

    st.json(st.session_state.plan)

    st.info(f"Execution mode: {mode}")

    if st.button(
        "Approve & Execute",
        disabled=st.session_state.executed
    ):

        st.session_state.executed = True

        try:

            with st.spinner("Executing tasks..."):

                result = run_execution(
                    st.session_state.plan,
                    approved=True,
                    mode=mode
                )

                st.session_state.results = result.get(
                    "results", []
                )

        except Exception as error:

            st.error(str(error))


if st.session_state.results:

    st.subheader("Execution Results")

    for result in st.session_state.results:

        if result.get("status") == "launch_requested":

            st.success(
                f"Launch requested: {result.get('application')}"
            )

        else:

            st.info(result.get("status"))

        st.json(result)


if st.sidebar.button("Clear Session"):

    st.session_state.plan = None

    st.session_state.results = []

    st.session_state.executed = False

    st.rerun()