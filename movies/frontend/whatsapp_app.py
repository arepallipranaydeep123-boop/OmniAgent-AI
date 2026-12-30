import streamlit as st

from messaging.graph import run_whatsapp_agent

from messaging.contacts import (
    add_contact,
    load_contacts,
    delete_contact
)

from messaging.message import (
    prepare_message,
    confirm_message
)

from messaging.whatsapp import WhatsAppAdapter


st.set_page_config(

    page_title="OmniAgent WhatsApp AI",

    page_icon="💬",

    layout="wide"
)


st.title("💬 OmniAgent WhatsApp AI")

st.caption(
    "Connect. Generate. Review. Communicate."
)


defaults = {

    "whatsapp_result": None,

    "whatsapp_draft": None,

    "whatsapp_execution": None
}


for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value


st.sidebar.header("WhatsApp AI")


mode = st.sidebar.radio(

    "Execution Mode",

    ["android", "web"],

    format_func=lambda x: x.title()
)


assistant_tab, contacts_tab = st.tabs([

    "💬 AI Assistant",

    "👥 Contact Manager"
])


# CONTACT MANAGEMENT

with contacts_tab:

    st.subheader("Add New Contact")

    with st.form("add_contact_form"):

        name = st.text_input("Contact Name")

        phone = st.text_input(

            "Phone Number",

            placeholder="+91 followed by mobile number"
        )

        submitted = st.form_submit_button(
            "Save Contact"
        )

        if submitted:

            try:

                add_contact(name, phone)

                st.success(
                    "Contact saved successfully."
                )

            except Exception as error:

                st.error(str(error))


    st.subheader("Saved Contacts")

    contacts = load_contacts()

    if not contacts:

        st.info("No contacts added yet.")

    for contact in contacts:

        left, right = st.columns([4, 1])

        with left:

            st.write(
                f"👤 {contact['name']}"
            )

            st.caption(
                contact["phone"]
            )

        with right:

            if st.button(

                "Delete",

                key=f"delete_{contact['phone']}"
            ):

                delete_contact(contact["phone"])

                st.session_state.whatsapp_draft = None

                st.session_state.whatsapp_execution = None

                st.rerun()


# AI ASSISTANT

with assistant_tab:

    command = st.text_input(

        "Enter your WhatsApp command",

        placeholder=(
            "Write a birthday wish to Rahul in Telugu"
        )
    )


    if st.button(
        "Generate Message",
        type="primary"
    ):

        for key in defaults:

            st.session_state[key] = None

        st.session_state.pop(
            "message_editor", None
        )

        st.session_state.pop(
            "recipient_selector", None
        )

        with st.spinner(
            "Understanding your command..."
        ):

            st.session_state.whatsapp_result = (
                run_whatsapp_agent(command)
            )


    result = st.session_state.whatsapp_result


    if result:

        if result["status"] == "error":

            st.error(result["error"])


        elif (
            result["status"]
            == "awaiting_launch_confirmation"
        ):

            st.info("Ready to open WhatsApp.")

            if st.button("Confirm & Open WhatsApp"):

                if mode == "android":

                    adapter = WhatsAppAdapter()

                    st.json(adapter.open_app())

                else:

                    st.link_button(

                        "Open WhatsApp Web",

                        "https://web.whatsapp.com/"
                    )


        elif result["status"] == "message_ready":

            st.subheader("Generated Message")

            message = st.text_area(

                "Edit Message",

                value=result["content"]["message"],

                height=180,

                key="message_editor"
            )


            st.download_button(

                "Download Message",

                data=message,

                file_name="whatsapp_message.txt"
            )


            st.subheader("Select Recipient")

            all_contacts = load_contacts()

            matches = result.get("contacts", [])

            matched_numbers = {
                c["phone"] for c in matches
            }

            current_matches = [

                c for c in all_contacts

                if c["phone"] in matched_numbers
            ]

            other_contacts = [

                c for c in all_contacts

                if c["phone"] not in matched_numbers
            ]

            options = current_matches + other_contacts


            if not options:

                st.warning(
                    "Add contacts using Contact Manager."
                )

            else:

                selected = st.selectbox(

                    "Choose Contact",

                    options=options,

                    index=None,

                    format_func=lambda c: (
                        f"{c['name']} ({c['phone']})"
                    ),

                    key="recipient_selector"
                )


                if st.button("Prepare Message"):

                    st.session_state.whatsapp_draft = None

                    st.session_state.whatsapp_execution = None

                    try:

                        if selected is None:

                            raise ValueError(
                                "Select a recipient."
                            )

                        draft = prepare_message(
                            selected,
                            message
                        )

                        st.session_state.whatsapp_draft = (
                            draft
                        )

                    except Exception as error:

                        st.error(str(error))


    draft = st.session_state.whatsapp_draft


    if draft:

        st.divider()

        st.subheader("Message Preview")

        st.write(
            f"Recipient: {draft['recipient']}"
        )

        st.write(
            f"Phone: {draft['phone']}"
        )

        st.info(draft["message"])

        st.caption(
            "This is the saved draft. "
            "Prepare again if you edit the message."
        )


        if st.session_state.whatsapp_execution is None:

            approved = st.checkbox(

                "I have reviewed this exact "
                "recipient and message.",

                key=f"approve_{draft['draft_id']}"
            )

            left, right = st.columns(2)

            with left:

                if st.button(

                    "Approve & Open Chat",

                    type="primary",

                    disabled=not approved
                ):

                    st.session_state.whatsapp_execution = (
                        confirm_message(

                            draft,

                            approved=True,

                            mode=mode
                        )
                    )

            with right:

                if st.button("Cancel Draft"):

                    st.session_state.whatsapp_draft = None

                    st.session_state.whatsapp_execution = None

                    st.rerun()


    execution = st.session_state.whatsapp_execution


    if execution:

        if (
            execution["status"]
            == "chat_launch_requested"
        ):

            st.success(
                "WhatsApp chat launch requested."
            )

            st.info(
                "Verify the recipient and message "
                "inside WhatsApp, then press Send."
            )

        else:

            st.error(
                "Unable to open WhatsApp chat."
            )

            st.write(
                "Check your Android connection "
                "or try Web mode."
            )


if st.sidebar.button("Clear Session"):

    for key in defaults:

        st.session_state[key] = None

    st.session_state.pop(
        "message_editor", None
    )

    st.session_state.pop(
        "recipient_selector", None
    )

    st.rerun()