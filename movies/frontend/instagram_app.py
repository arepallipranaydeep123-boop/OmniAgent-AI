import streamlit as st

from pathlib import Path

from social.graph import run_instagram_agent

from social.image_manager import save_image

from social.instagram import InstagramAdapter

from social.post import (
    prepare_post,
    confirm_post
)


st.set_page_config(
    page_title="OmniAgent Instagram AI",
    page_icon="📸",
    layout="wide"
)

st.title("📸 OmniAgent Instagram AI")

st.caption(
    "Generate. Create. Review. Share."
)


defaults = {

    "instagram_result": None,

    "instagram_draft": None,

    "instagram_execution": None
}


for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value


st.sidebar.header("Instagram AI Agent")

st.sidebar.write("Caption Generation")

st.sidebar.write("Hashtag Generation")

st.sidebar.write("Image Preparation")

st.sidebar.write("Android Integration")


command = st.text_input(

    "Enter your Instagram command",

    placeholder=(
        "Generate a professional caption "
        "for my Python project"
    )
)


if st.button(
    "Generate Content",
    type="primary"
):

    for key in defaults:

        st.session_state[key] = None

    st.session_state.pop(
        "caption_editor", None
    )

    st.session_state.pop(
        "hashtag_editor", None
    )

    with st.spinner(
        "Understanding your command..."
    ):

        st.session_state.instagram_result = (
            run_instagram_agent(command)
        )


result = st.session_state.instagram_result


if result:

    if result["status"] == "error":

        st.error(result["error"])


    elif (
        result["status"]
        == "awaiting_launch_confirmation"
    ):

        st.info(
            "Ready to open Instagram."
        )

        if st.button("Confirm & Open Instagram"):

            adapter = InstagramAdapter()

            st.json(adapter.open_app())


    elif result["status"] == "content_ready":

        content = result["content"]

        st.subheader("Generated Content")

        caption = st.text_area(

            "Edit Caption",

            value=content["caption"],

            height=150,

            key="caption_editor"
        )

        hashtags = st.text_area(

            "Edit Hashtags",

            value=" ".join(
                content["hashtags"]
            ),

            key="hashtag_editor"
        )

        full_caption = (
            caption + "\n\n" + hashtags
        ).strip()

        st.caption(
            f"Characters: {len(full_caption)}"
        )

        st.download_button(

            "Download Caption",

            data=full_caption,

            file_name="instagram_caption.txt"
        )


        st.subheader("Select Post Image")

        uploaded_file = st.file_uploader(

            "Upload your image",

            type=["jpg", "jpeg", "png", "webp"]
        )

        if uploaded_file:

            st.image(
                uploaded_file,
                width=300
            )


        if st.button("Prepare Post"):

            st.session_state.instagram_draft = None

            st.session_state.instagram_execution = None

            try:

                if uploaded_file is None:

                    raise ValueError(
                        "Select an image first."
                    )

                image = save_image(
                    uploaded_file.getvalue()
                )

                edited_content = {

                    "caption": caption,

                    "hashtags": [
                        tag for tag in hashtags.split()
                        if tag.startswith("#")
                    ]
                }

                draft = prepare_post(
                    edited_content,
                    image
                )

                st.session_state.instagram_draft = (
                    draft
                )

            except Exception as error:

                st.error(str(error))


draft = st.session_state.instagram_draft


if draft:

    st.divider()

    st.subheader("Instagram Post Preview")

    left, right = st.columns(2)

    with left:

        if draft["image"]:

            st.image(
                draft["image"]["path"],
                use_container_width=True
            )

    with right:

        st.write(draft["full_caption"])

        st.caption(
            "Review the exact post draft "
            "before approving."
        )

        st.download_button(

            "Download Prepared Caption",

            data=draft["full_caption"],

            file_name="prepared_caption.txt"
        )

        if draft["image"]:

            image_bytes = Path(
                draft["image"]["path"]
            ).read_bytes()

            st.download_button(

                "Download Prepared Image",

                data=image_bytes,

                file_name="instagram_post.jpg",

                mime="image/jpeg"
            )


    st.info(
        "Confirmation opens Instagram only. "
        "It does not publish the post."
    )

    if st.session_state.instagram_execution is None:

        approve, cancel = st.columns(2)

        with approve:

            if st.button(
                "Approve & Open Instagram",
                type="primary"
            ):

                st.session_state.instagram_execution = (
                    confirm_post(
                        draft,
                        approved=True
                    )
                )

        with cancel:

            if st.button("Cancel Draft"):

                st.session_state.instagram_draft = None

                st.session_state.instagram_execution = None

                st.rerun()


execution = st.session_state.instagram_execution


if execution:

    if execution["status"] == "launch_requested":

        st.success(
            "Instagram launch requested. "
            "Check your smartphone."
        )

        st.write(
            "Transfer your prepared image to your phone, "
            "select it in Instagram and paste the caption."
        )

    else:

        st.error(
            "Instagram could not be launched."
        )

        launch_result = execution.get("launch_result", {})
        launch_error = (
            launch_result.get("output")
            or launch_result.get("message")
        )

        if launch_error:

            st.code(launch_error.strip())

        st.info(
            "Connect your Android phone with USB debugging enabled "
            "and authorize this computer. Confirm `adb devices` lists "
            "the phone as `device`, then retry."
        )

    st.link_button(
        "Open Instagram Website",
        "https://www.instagram.com/"
    )

    with st.expander("Execution details"):

        st.json(execution)


if st.sidebar.button("Clear Session"):

    for key in defaults:

        st.session_state[key] = None

    st.session_state.pop(
        "caption_editor", None
    )

    st.session_state.pop(
        "hashtag_editor", None
    )

    st.rerun()