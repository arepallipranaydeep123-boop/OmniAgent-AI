import streamlit as st

from food.graph import run_food_agent

from food.order import (
    prepare_order,
    confirm_order
)


st.set_page_config(
    page_title="OmniAgent Food AI",
    page_icon="🍔",
    layout="wide"
)

st.title("🍔 OmniAgent Food AI")

st.caption(
    "Search. Compare. Select. Confirm."
)

st.warning(
    "Prototype: restaurant names, ratings and "
    "prices are fictional sample data."
)


defaults = {
    "food_result": None,
    "order_draft": None,
    "order_result": None
}

for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value


st.sidebar.header("Food Delivery Agent")

st.sidebar.write("Supported platforms")

st.sidebar.write("🟠 Swiggy")

st.sidebar.write("🔴 Zomato")

st.sidebar.info(
    "Android phone must be connected through ADB "
    "to launch the selected application."
)


command = st.text_input(
    "What would you like to eat?",
    placeholder=(
        "Find chicken biryani under 300 rupees"
    )
)


if st.button(
    "Search Food",
    type="primary"
):

    st.session_state.food_result = None

    st.session_state.order_draft = None

    st.session_state.order_result = None

    if not command.strip():

        st.warning("Please enter a food request.")

    else:

        with st.spinner(
            "Understanding your food request..."
        ):

            st.session_state.food_result = (
                run_food_agent(command)
            )


result = st.session_state.food_result


if result:

    if result.get("status") == "error":

        st.error(
            result.get("error", "Search failed")
        )

    elif result.get("status") == "no_results":

        st.warning(
            "No food items match your requirements."
        )

    else:

        request = result["request"]

        items = result.get("results", [])

        st.subheader("Your Requirements")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Food",
            request["food"].title()
        )

        col2.metric(
            "Quantity",
            request["quantity"]
        )

        budget = request.get("budget")

        col3.metric(
            "Budget",
            f"₹{budget}" if budget is not None
            else "Not specified"
        )

        st.subheader("Available Food Options")

        st.write(
            f"{len(items)} matching sample options"
        )

        for index, item in enumerate(items):

            with st.container(border=True):

                left, right = st.columns([3, 1])

                with left:

                    if item["platform"] == "swiggy":

                        st.markdown("🟠 **Swiggy**")

                    else:

                        st.markdown("🔴 **Zomato**")

                    st.subheader(item["restaurant"])

                    st.write(item["food"])

                    st.write(
                        f"⭐ Sample rating: {item['rating']}"
                    )

                    st.write(
                        f"Quantity: {item['quantity']}"
                    )

                    st.write(
                        f"Delivery fee: ₹{item['delivery_fee']}"
                    )

                with right:

                    st.metric(
                        "Estimated Total",
                        f"₹{item['estimated_total']}"
                    )

                    if index == 0:

                        st.caption(
                            "Top matching option"
                        )

                    if st.button(
                        "Select",
                        key=f"select_{item['id']}"
                    ):

                        st.session_state.order_draft = (
                            prepare_order(item)
                        )

                        st.session_state.order_result = None


draft = st.session_state.order_draft


if draft:

    st.divider()

    st.subheader("Order Draft")

    st.write(
        f"Platform: {draft['platform'].title()}"
    )

    st.write(
        f"Restaurant: {draft['restaurant']}"
    )

    st.write(
        f"Food: {draft['food']}"
    )

    st.write(
        f"Quantity: {draft['quantity']}"
    )

    st.write(
        f"Subtotal: ₹{draft['subtotal']}"
    )

    st.write(
        f"Delivery fee: ₹{draft['delivery_fee']}"
    )

    st.metric(
        "Estimated Total",
        f"₹{draft['estimated_total']}"
    )

    st.info(
        "This is a sample order draft. "
        "No food will be purchased automatically."
    )

    if st.session_state.order_result is None:

        approve, cancel = st.columns(2)

        with approve:

            if st.button(
                "Confirm & Open App",
                type="primary"
            ):

                with st.spinner(
                    "Launching application..."
                ):

                    st.session_state.order_result = (
                        confirm_order(
                            draft,
                            approved=True
                        )
                    )

        with cancel:

            if st.button("Cancel Order Draft"):

                st.session_state.order_draft = None

                st.session_state.order_result = None

                st.rerun()


order_result = st.session_state.order_result


if order_result:

    if order_result["status"] == "app_launch_requested":

        st.success(
            "Application launch requested. "
            "Check your smartphone."
        )

    else:

        st.error(
            "Unable to launch the application."
        )

    st.write(
        "Verify the actual restaurant and price "
        "inside the official app."
    )

    with st.expander("Execution details"):

        st.json(order_result)


if st.sidebar.button("Clear Session"):

    for key in defaults:

        st.session_state[key] = None

    st.rerun()