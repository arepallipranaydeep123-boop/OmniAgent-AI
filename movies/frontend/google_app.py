import streamlit as st

from google_services.graph import (
    run_google_agent,
    fetch_emails
)

from google_services.youtube import YouTubeAgent

from google_services.gmail import GmailAgent

from google_services.android import open_android_app

from google_services.email_ai import (
    summarize_email,
    generate_reply
)


st.set_page_config(

    page_title="OmniAgent Google AI",

    page_icon="📧",

    layout="wide"
)


st.title("OmniAgent YouTube & Gmail AI")

st.caption(
    "Search. Learn. Read. Communicate."
)


defaults = {

    "google_result": None,

    "google_emails": [],

    "google_summary": "",

    "google_reply": ""
}


for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value


mode = st.sidebar.radio(

    "Application Launch Mode",

    ["web", "android"]
)


assistant_tab, youtube_tab = st.tabs([

    "AI Assistant",

    "YouTube Search"
])


with assistant_tab:

    command = st.text_input(

        "Enter your command",

        placeholder=(
            "Show my latest five emails"
        )
    )


    if st.button(
        "Execute Command",
        type="primary"
    ):

        for key, value in defaults.items():

            st.session_state[key] = value

        with st.spinner("Processing command..."):

            st.session_state.google_result = (
                run_google_agent(command)
            )


    result = st.session_state.google_result


    if result:

        status = result["status"]


        if status == "error":

            st.error(result["error"])


        elif status == "videos_ready":

            st.subheader("YouTube Results")

            for video in result["videos"]:

                left, right = st.columns([1, 3])

                with left:

                    st.image(
                        video["thumbnail"]
                    )

                with right:

                    st.write(video["title"])

                    st.caption(video["channel"])

                    st.link_button(

                        "Watch Video",

                        video["url"]
                    )

                st.divider()


        elif status == "draft_ready":

            st.subheader("Generated Email Draft")

            draft = st.text_area(

                "Review and edit",

                value=result["draft"],

                height=300
            )

            st.download_button(

                "Download Email Draft",

                data=draft,

                file_name="email_draft.txt"
            )

            st.link_button(

                "Open Gmail",

                "https://mail.google.com/"
            )


        elif status == (
            "awaiting_launch_confirmation"
        ):

            application = result[
                "request"
            ]["application"]

            st.info(
                f"Ready to open {application}"
            )

            if mode == "android":

                if st.button("Confirm & Open"):

                    st.json(

                        open_android_app(
                            application
                        )
                    )

            else:

                urls = {

                    "youtube":
                    "https://www.youtube.com/",

                    "gmail":
                    "https://mail.google.com/"
                }

                st.link_button(

                    "Open Application",

                    urls[application]
                )


        elif status == (
            "awaiting_gmail_permission"
        ):

            st.subheader("Gmail Access")

            st.info(
                "This operation will retrieve "
                "emails from your authorized account."
            )

            if st.button(
                "Approve & Read Gmail"
            ):

                try:

                    with st.spinner(
                        "Retrieving emails..."
                    ):

                        st.session_state.google_emails = (
                            fetch_emails(
                                result["request"]
                            )
                        )

                except Exception as error:

                    st.error(
                        type(error).__name__
                    )


    emails = st.session_state.google_emails


    if emails:

        st.subheader("Retrieved Emails")

        for email in emails:

            with st.expander(
                email["subject"]
            ):

                st.write(
                    "From:", email["sender"]
                )

                st.caption(email["date"])

                st.write(email["snippet"])


        selected = st.selectbox(

            "Select email for AI processing",

            emails,

            index=None,

            format_func=lambda e: e["subject"]
        )


        if selected:

            permission = st.checkbox(

                "Allow the selected email content "
                "to be processed by Groq.",

                key=f"consent_{selected['id']}"
            )


            if st.button(

                "Summarize Email",

                disabled=not permission
            ):

                try:

                    full_email = GmailAgent().get_email(

                        selected["id"]
                    )

                    st.session_state.google_summary = (
                        summarize_email(full_email)
                    )

                except Exception as error:

                    st.error(
                        type(error).__name__
                    )


            instructions = st.text_area(

                "Reply instructions",

                placeholder=(
                    "Thank them and confirm "
                    "my availability."
                )
            )


            if st.button(

                "Generate Reply",

                disabled=(
                    not permission
                    or not instructions.strip()
                )
            ):

                try:

                    full_email = GmailAgent().get_email(

                        selected["id"]
                    )

                    st.session_state.google_reply = (
                        generate_reply(

                            full_email,

                            instructions
                        )
                    )

                except Exception as error:

                    st.error(
                        type(error).__name__
                    )


    if st.session_state.google_summary:

        st.subheader("AI Email Summary")

        st.write(
            st.session_state.google_summary
        )


    if st.session_state.google_reply:

        st.subheader("AI Email Reply Draft")

        st.write(
            st.session_state.google_reply
        )

        st.download_button(

            "Download Reply",

            data=st.session_state.google_reply,

            file_name="email_reply.txt"
        )


with youtube_tab:

    st.subheader("Search YouTube")

    query = st.text_input(

        "Search videos",

        placeholder="Python full course Telugu"
    )

    if query.strip():

        agent = YouTubeAgent()

        st.link_button(

            "Search Directly on YouTube",

            agent.search_url(query)
        )

    st.caption(
        "Direct YouTube search works "
        "without an API key."
    )


if st.sidebar.button("Clear Session"):

    for key, value in defaults.items():

        st.session_state[key] = value

    st.rerun()