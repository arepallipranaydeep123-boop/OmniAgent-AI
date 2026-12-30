from typing import TypedDict

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from shopping.planner import understand_command

from shopping.catalog import search_products

from shopping.comparison import (
    filter_products,
    compare_prices,
    recommend_product
)


class ShoppingState(TypedDict, total=False):

    command: str

    request: dict

    products: list[dict]

    comparisons: list[dict]

    recommendation: dict | None

    status: str

    error: str


def planner_node(state):

    request = understand_command(
        state["command"]
    )

    return {

        "request": request,

        "status": "planned"
    }


def route_command(state):

    if state["request"]["action"] == "open":

        return "launch"

    return "search"


def launch_node(state):

    return {
        "status": "awaiting_launch_confirmation"
    }


def search_node(state):

    request = state["request"]

    products = search_products(

        request["product"],

        request["platform"]
    )

    return {

        "products": products,

        "status": "products_found"
    }


def filter_node(state):

    request = state["request"]

    products = filter_products(

        state["products"],

        request["budget"],

        request["min_rating"],

        request["quantity"]
    )

    return {
        "products": products
    }


def comparison_node(state):

    products = state["products"]

    return {

        "comparisons": compare_prices(products),

        "recommendation": recommend_product(
            products
        ),

        "status": "results_ready"
    }


builder = StateGraph(ShoppingState)

builder.add_node("planner", planner_node)

builder.add_node("launch", launch_node)

builder.add_node("search", search_node)

builder.add_node("filter", filter_node)

builder.add_node("compare", comparison_node)


builder.add_edge(START, "planner")

builder.add_conditional_edges(

    "planner",

    route_command,

    {
        "launch": "launch",
        "search": "search"
    }
)

builder.add_edge("search", "filter")

builder.add_edge("filter", "compare")

builder.add_edge("compare", END)

builder.add_edge("launch", END)


shopping_graph = builder.compile()


def run_shopping_agent(command):

    if not command.strip():

        return {
            "status": "error",
            "error": "Enter a shopping command."
        }

    try:

        return shopping_graph.invoke({

            "command": command
        })

    except Exception as error:

        return {

            "status": "error",

            "error": str(error)
        }