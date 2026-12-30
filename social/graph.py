from typing import TypedDict

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from social.planner import (
    understand_instagram_command
)

from social.caption import generate_content


class InstagramState(TypedDict, total=False):

    command: str

    request: dict

    content: dict

    status: str

    error: str


def planner_node(state):

    try:

        request = understand_instagram_command(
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


def route_command(state):

    if state.get("status") == "error":

        return "finish"

    if state["request"]["action"] == "open":

        return "launch"

    return "generate"


def launch_node(state):

    return {
        "status": "awaiting_launch_confirmation"
    }


def generate_node(state):

    try:

        content = generate_content(
            state["request"]
        )

        return {
            "content": content,
            "status": "content_ready"
        }

    except Exception as error:

        return {
            "status": "error",
            "error": str(error)
        }


def finish_node(state):

    return {}


builder = StateGraph(InstagramState)

builder.add_node(
    "planner",
    planner_node
)

builder.add_node(
    "launch",
    launch_node
)

builder.add_node(
    "generate",
    generate_node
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

    route_command,

    {
        "launch": "launch",
        "generate": "generate",
        "finish": "finish"
    }
)

builder.add_edge("launch", END)

builder.add_edge("generate", END)

builder.add_edge("finish", END)


instagram_graph = builder.compile()


def run_instagram_agent(command):

    if not command.strip():

        return {
            "status": "error",
            "error": "Enter an Instagram command."
        }

    return instagram_graph.invoke({
        "command": command
    })