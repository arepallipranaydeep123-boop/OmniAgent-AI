from pathlib import Path

import streamlit as st

from agent.multi_planner import create_multi_plan

from agent.execution_graph import run_execution

from agent.graph import run_agent

from adapters.registry import APP_REGISTRY

from automation.workflows import run_demo_search


st.set_page_config(
    page_title="OmniAgent AI",
    page_icon="🤖",
    layout="wide"
)


st.title("🤖 OmniAgent AI")

st.caption(
    "One AI. All Your Apps. One Command."
)


defaults = {
    "messages": [],
    "plan": None,
    "results": [],
    "executed": False
}

for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value


with st.sidebar:

    st.header("OmniAgent AI")

    st.sidebar.page_link(
        "pages/food_app.py",
        label="Food Delivery AI",
        icon="🍔"
    )

    st.success(
        "Day 4 - Browser Automation"
    )

    browser_mode = st.toggle(
        "Enable Playwright",
        value=True
    )

    if browser_mode:

        st.info(
            "Browser inspection mode"
        )

    else:

        st.info(
            "Normal website launcher"
        )

    st.subheader("Applications")

    for key, app in APP_REGISTRY.items():

        st.markdown(
            f"[{app.name}]({app.url})"
        )

    if st.button("Clear Conversation"):

        st.session_state.messages = []
        st.session_state.plan = None
        st.session_state.results = []
        st.session_state.executed = False

        st.rerun()


assistant_tab, demo_tab = st.tabs([
    "AI Assistant",
    "Browser Demo"
])


with assistant_tab:

    chat_col, task_col = st.columns([2, 1])

    with chat_col:

        st.subheader("AI Assistant")

        for message in st.session_state.messages:

            with st.chat_message(
                message["role"]
            ):

                st.write(message["content"])

        command = st.chat_input(
            "Enter your command..."
        )

        if command:

            st.session_state.messages.append({
                "role": "user",
                "content": command
            })

            with st.chat_message("user"):

                st.write(command)

            with st.chat_message("assistant"):

                with st.spinner(
                    "Understanding command..."
                ):

                    st.session_state.plan = None

                    st.session_state.results = []

                    st.session_state.executed = False

                    try:

                        plan = create_multi_plan(
                            command
                        )

                        if plan.get("tasks"):

                            st.session_state.plan = plan

                            reply = (
                                f"Prepared "
                                f"{len(plan['tasks'])} "
                                f"task(s). Review and "
                                f"approve execution."
                            )

                        else:

                            result = run_agent(
                                command
                            )

                            reply = result.get(
                                "final_response",
                                "No response."
                            )

                        st.write(reply)

                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": reply
                        })

                    except Exception as error:

                        st.error(
                            type(error).__name__
                        )


    with task_col:

        st.subheader("Task Planner")

        plan = st.session_state.plan

        if plan:

            st.json(plan)

            st.warning(
                "Only approved navigation and "
                "inspection are executed."
            )

            if st.button(
                "Approve & Execute",
                type="primary",
                disabled=st.session_state.executed
            ):

                with st.spinner(
                    "Executing browser tasks..."
                ):

                    try:

                        result = run_execution(
                            plan,
                            approved=True,
                            mode="web"
                        )

                        st.session_state.results = (
                            result.get("results", [])
                        )

                        st.session_state.executed = True

                        st.rerun()

                    except Exception as error:

                        st.error(
                            type(error).__name__
                        )

        else:

            st.info(
                "Enter a command to generate tasks."
            )


    if st.session_state.results:

        st.divider()

        st.subheader("Browser Execution Results")

        for result in st.session_state.results:

            application = result.get(
                "application",
                "Application"
            )

            status = result.get(
                "status",
                "Unknown"
            )

            st.markdown(
                f"### {application}"
            )

            st.write("Status:", status)

            if status == "inspection_completed":

                content = result.get(
                    "content", {}
                )

                st.success(
                    content.get("title", "")
                )

                st.write(
                    content.get("url", "")
                )

                screenshot = result.get(
                    "screenshot"
                )

                if screenshot:

                    if Path(screenshot).exists():

                        st.image(
                            screenshot,
                            caption="Browser screenshot"
                        )

                with st.expander(
                    "Extracted page content"
                ):

                    st.text(
                        content.get("text", "")
                    )

                with st.expander(
                    "Extracted links"
                ):

                    st.json(
                        content.get("links", [])
                    )

            else:

                st.json(result)


with demo_tab:

    st.subheader(
        "Local Browser Automation Demo"
    )

    st.write(
        "Test automatic typing, clicking, "
        "content extraction and screenshots."
    )

    query = st.text_input(
        "Enter product name",
        value="Chicken Biryani"
    )

    if st.button("Run Browser Demo"):

        try:

            with st.spinner(
                "Running Playwright..."
            ):

                result = run_demo_search(
                    query,
                    headless=True
                )

            st.success(
                result["result"]
            )

            st.image(
                result["screenshot"],
                caption="Automated browser screenshot"
            )

            st.json(result)

        except Exception as error:

            st.error(
                type(error).__name__
            )

            st.sidebar.page_link(

    "pages/whatsapp_app.py",

    label="WhatsApp AI",

    icon="💬"
)
            st.sidebar.page_link(

    "pages/shopping_app.py",

    label="Shopping AI",

    icon="🛒"
)

st.sidebar.page_link(

    "pages/google_app.py",

    label="YouTube & Gmail AI",

    icon="📧"
)
st.sidebar.page_link(

    "pages/voice_app.py",

    label="Voice Assistant",

    icon="🎙️"
)
st.sidebar.page_link(

    "pages/vision_memory_app.py",

    label="Vision & Memory",

    icon="🧠"
)