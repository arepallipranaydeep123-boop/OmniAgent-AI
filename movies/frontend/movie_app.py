import streamlit as st

from movies.graph import run_movie_agent

from movies.booking import (
    prepare_booking,
    confirm_booking
)


st.set_page_config(
    page_title="OmniAgent Movie AI",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 OmniAgent Movie AI")

st.caption(
    "Search. Compare. Select. Book."
)

st.warning(
    "Prototype: all movie listings, prices "
    "and seat counts are fictional."
)


defaults = {
    "movie_result": None,
    "booking_draft": None,
    "booking_result": None
}

for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value


st.sidebar.header("Movie Booking Agent")

st.sidebar.write("Platform: BookMyShow")

st.sidebar.info(
    "Connect your Android phone using USB "
    "to launch BookMyShow."
)


command = st.text_input(
    "Enter your movie request",
    placeholder=(
        "Find 2 Telugu movie tickets "
        "in Warangal under 500 rupees"
    )
)


if st.button(
    "Search Movies",
    type="primary"
):

    for key in defaults:

        st.session_state[key] = None

    if not command.strip():

        st.warning("Enter a movie request.")

    else:

        with st.spinner(
            "Finding matching movie shows..."
        ):

            st.session_state.movie_result = (
                run_movie_agent(command)
            )


result = st.session_state.movie_result


if result:

    if result.get("status") == "error":

        st.error(
            result.get("error", "Search failed")
        )

    elif result.get("status") == "no_results":

        st.warning(
            "No matching sample movie shows."
        )

    else:

        request = result["request"]

        shows = result.get("results", [])

        st.subheader("Your Requirements")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "City",
            request["city"].title()
        )

        c2.metric(
            "Tickets",
            request["tickets"]
        )

        budget = request.get("budget")

        c3.metric(
            "Budget",
            f"₹{budget}" if budget is not None
            else "Not specified"
        )

        c4.metric(
            "Matching Shows",
            len(shows)
        )

        st.write(
            "Show date:",
            request["show_date"]
        )

        st.subheader("Available Sample Shows")

        for index, show in enumerate(shows):

            with st.container(border=True):

                left, right = st.columns([3, 1])

                with left:

                    st.subheader(
                        show["movie"]
                    )

                    st.write(
                        f"🎭 {show['theatre']}"
                    )

                    st.write(
                        f"📍 {show['city']}"
                    )

                    st.write(
                        f"🗣️ {show['language']} "
                        f"| {show['format']}"
                    )

                    st.write(
                        f"🕒 {show['show_time']}"
                    )

                    st.write(
                        f"⭐ Sample rating: "
                        f"{show['rating']}/10"
                    )

                    st.write(
                        f"Sample seats: "
                        f"{show['available_seats']}"
                    )

                with right:

                    st.metric(
                        "Estimated Total",
                        f"₹{show['estimated_total']}"
                    )

                    st.caption(
                        f"{show['tickets']} tickets"
                    )

                    if index == 0:

                        st.caption(
                            "Top matching show"
                        )

                    if st.button(
                        "Select Show",
                        key=f"show_{show['id']}"
                    ):

                        st.session_state.booking_draft = (
                            prepare_booking(show)
                        )

                        st.session_state.booking_result = None


draft = st.session_state.booking_draft


if draft:

    st.divider()

    st.subheader("🎟️ Booking Draft")

    st.write(
        f"Movie: {draft['movie']}"
    )

    st.write(
        f"Theatre: {draft['theatre']}"
    )

    st.write(
        f"City: {draft['city']}"
    )

    st.write(
        f"Date: {draft['show_date']}"
    )

    st.write(
        f"Showtime: {draft['show_time']}"
    )

    st.write(
        f"Tickets: {draft['tickets']}"
    )

    st.write(
        f"Ticket subtotal: ₹{draft['subtotal']}"
    )

    st.write(
        f"Booking fees: ₹{draft['booking_fee']}"
    )

    st.metric(
        "Estimated Total",
        f"₹{draft['estimated_total']}"
    )

    st.info(
        "No tickets will be purchased. "
        "Confirmation only opens BookMyShow."
    )

    if st.session_state.booking_result is None:

        approve, cancel = st.columns(2)

        with approve:

            if st.button(
                "Confirm & Open BookMyShow",
                type="primary"
            ):

                with st.spinner(
                    "Opening BookMyShow..."
                ):

                    st.session_state.booking_result = (
                        confirm_booking(
                            draft,
                            approved=True
                        )
                    )

        with cancel:

            if st.button("Cancel Booking Draft"):

                st.session_state.booking_draft = None

                st.session_state.booking_result = None

                st.rerun()


booking_result = st.session_state.booking_result


if booking_result:

    if (
        booking_result["status"]
        == "app_launch_requested"
    ):

        st.success(
            "BookMyShow launch requested. "
            "Check your smartphone."
        )

    else:

        st.error(
            "Unable to launch BookMyShow."
        )

    st.link_button(
        "Open BookMyShow Website",
        "https://in.bookmyshow.com/"
    )

    st.write(
        "Verify the real show, seats and "
        "final price before booking."
    )

    with st.expander("Execution details"):

        st.json(booking_result)


if st.sidebar.button("Clear Session"):

    for key in defaults:

        st.session_state[key] = None

    st.rerun()