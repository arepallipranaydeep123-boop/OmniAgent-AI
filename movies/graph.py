from typing import TypedDict

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from movies.planner import (
    understand_movie_command
)

from movies.service import search_movies


class MovieState(TypedDict, total=False):

    command: str

    request: dict

    results: list[dict]

    recommendation: dict

    status: str

    error: str


def planner_node(state):

    try:

        request = understand_movie_command(
            state["command"]
        )

        return {
            "request": request,
            "status": "planned"
        }

    except Exception as error:

        return {
            "status": "error",
            "error": str(error)
        }


def route_after_planning(state):

    if state.get("status") == "error":

        return "finish"

    return "search"


def search_node(state):

    try:

        results = search_movies(
            state["request"]
        )

        return {
            "results": results,
            "status": "searched"
        }

    except Exception as error:

        return {
            "status": "error",
            "error": str(error)
        }


def recommendation_node(state):

    if state.get("status") == "error":

        return {}

    results = state.get("results", [])

    if not results:

        return {
            "status": "no_results"
        }

    return {
        "recommendation": results[0],
        "status": "completed"
    }


def finish_node(state):

    return {}


builder = StateGraph(MovieState)

builder.add_node(
    "planner",
    planner_node
)

builder.add_node(
    "search",
    search_node
)

builder.add_node(
    "recommend",
    recommendation_node
)

builder.add_node(
    "finish",
    finish_node
)

builder.add_edge(
    START,
    "planner"
)

builder.add_conditional_edges(
    "planner",
    route_after_planning,
    {
        "search": "search",
        "finish": "finish"
    }
)

builder.add_edge(
    "search",
    "recommend"
)

builder.add_edge(
    "recommend",
    END
)

builder.add_edge(
    "finish",
    END
)

movie_graph = builder.compile()


def run_movie_agent(command):

    if not command.strip():

        return {
            "status": "error",
            "error": "Enter a movie request."
        }

    return movie_graph.invoke({
        "command": command
    })