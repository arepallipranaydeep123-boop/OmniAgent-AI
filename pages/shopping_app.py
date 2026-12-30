import streamlit as st
import pandas as pd

from shopping.graph import run_shopping_agent

from shopping.adapter import ShoppingAdapter

from shopping.cart import (
    prepare_cart,
    confirm_cart
)


st.set_page_config(
    page_title="OmniAgent Shopping AI",
    page_icon="🛒",
    layout="wide"
)

st.title("🛒 OmniAgent Shopping AI")

st.warning(
    "Demonstration catalog only. "
    "Prices and stock are not live."
)

adapter = ShoppingAdapter()


defaults = {

    "shopping_result": None,

    "shopping_cart": None,

    "shopping_execution": None
}


for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value


mode = st.sidebar.radio(

    "Application Launch Mode",

    ["web", "android"]
)


command = st.text_input(

    "Enter shopping command",

    placeholder=(
        "Compare smartphones under 20000"
    )
)


if st.button("Search Products", type="primary"):

    for key in defaults:

        st.session_state[key] = None

    with st.spinner("Searching sample catalog..."):

        st.session_state.shopping_result = (
            run_shopping_agent(command)
        )


result = st.session_state.shopping_result


if result:

    if result["status"] == "error":

        st.error(result["error"])


    elif result["status"] == (
        "awaiting_launch_confirmation"
    ):

        platform = result["request"]["platform"]

        if platform == "both":

            platform = st.selectbox(

                "Choose application",

                ["amazon", "flipkart"]
            )

        if st.button("Confirm & Open Application"):

            try:

                st.json(
                    adapter.open_app(platform, mode)
                )

            except Exception as error:

                st.error(str(error))


    elif result["status"] == "results_ready":

        request = result["request"]

        products = result["products"]

        st.subheader("Search Results")

        if products:

            st.dataframe(

                pd.DataFrame(products),

                use_container_width=True,

                hide_index=True
            )

        else:

            st.info(
                "No matching sample products."
            )


        st.subheader("Search Real Marketplaces")

        query = request["product"]

        if query:

            left, right = st.columns(2)

            with left:

                st.link_button(

                    "Search Amazon",

                    adapter.search_url(
                        "amazon",
                        query
                    )
                )

            with right:

                st.link_button(

                    "Search Flipkart",

                    adapter.search_url(
                        "flipkart",
                        query
                    )
                )


        comparisons = result["comparisons"]

        if comparisons:

            st.subheader("Sample Price Comparison")

            st.dataframe(

                pd.DataFrame(comparisons),

                use_container_width=True,

                hide_index=True
            )


        recommendation = result["recommendation"]

        if recommendation:

            st.subheader("Highest-rated Sample Product")

            st.write(recommendation["name"])

            st.metric(

                "Sample Price",

                f"₹{recommendation['price']:,.0f}"
            )


        if products:

            st.subheader("Select Product")

            selected = st.selectbox(

                "Choose a sample product",

                products,

                index=None,

                format_func=lambda p: (

                    f"{p['name']} | "

                    f"{p['platform']} | "

                    f"₹{p['price']:,.0f}"
                )
            )


            quantity = st.number_input(

                "Quantity",

                min_value=1,

                max_value=100,

                value=request["quantity"]
            )


            if st.button("Prepare Shopping Cart"):

                st.session_state.shopping_cart = None

                st.session_state.shopping_execution = None

                try:

                    if selected is None:

                        raise ValueError(
                            "Select a product first."
                        )

                    st.session_state.shopping_cart = (
                        prepare_cart(

                            selected,

                            quantity,

                            request["budget"]
                        )
                    )

                except Exception as error:

                    st.error(str(error))


cart = st.session_state.shopping_cart


if cart:

    st.divider()

    st.subheader("Shopping Cart Preview")

    st.write(cart["product"]["name"])

    st.write(
        "Platform:",
        cart["product"]["platform"]
    )

    st.write(
        "Quantity:",
        cart["quantity"]
    )

    st.metric(

        "Sample Estimated Total",

        f"₹{cart['estimated_total']:,.0f}"
    )

    st.info(
        "No actual marketplace cart "
        "or order has been created."
    )


    if st.session_state.shopping_execution is None:

        approved = st.checkbox(

            "I have reviewed this selection.",

            key=f"approve_{cart['cart_id']}"
        )

        if st.button(

            "Approve & Open Marketplace",

            disabled=not approved,

            type="primary"
        ):

            try:

                st.session_state.shopping_execution = (
                    confirm_cart(
                        cart,
                        approved=True
                    )
                )

            except Exception as error:

                st.error(str(error))


        if st.button("Cancel Cart"):

            st.session_state.shopping_cart = None

            st.session_state.shopping_execution = None

            st.rerun()


execution = st.session_state.shopping_execution


if execution:

    if execution["status"] == "launch_requested":

        st.success(
            "Marketplace launch requested. "
            "Verify real prices and availability."
        )

    else:

        st.error("Marketplace launch failed.")


if st.sidebar.button("Clear Session"):

    for key in defaults:

        st.session_state[key] = None

    st.rerun()