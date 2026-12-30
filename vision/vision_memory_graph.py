from typing import TypedDict

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from vision.analyzer import analyze_screenshot

from memory.database import initialize_database

from memory.assistant import personalized_response

from memory.history import (
    save_message,
    log_task
)


class VisionMemoryState(TypedDict, total=False):

    command: str

    image_path: str

    image_approved: bool

    use_memory: bool

    save_conversation: bool

    response: str

    status: str

    error: str


def initialize_node(state):

    initialize_database()

    return {
        "status": "initialized"
    }


def route_command(state):

    if state.get("image_path"):

        if not state.get("image_approved"):

            return "permission"

        return "vision"

    return "memory"


def permission_node(state):

    return {

        "status": "approval_required",

        "response": (
            "Approve screenshot analysis first."
        )
    }


def vision_node(state):

    response = analyze_screenshot(

        state["image_path"],

        state["command"]
    )

    log_task(

        application="vision",

        action="analyze_screenshot",

        status="completed"
    )

    return {

        "response": response,

        "status": "completed"
    }


def memory_node(state):

    response = personalized_response(

        state["command"],

        use_memory=state.get(
            "use_memory",
            False
        )
    )

    return {

        "response": response,

        "status": "completed"
    }


def save_node(state):

    if state.get("save_conversation"):

        save_message(

            "user",

            state["command"]
        )

        save_message(

            "assistant",

            state["response"]
        )

    return {}


builder = StateGraph(VisionMemoryState)


builder.add_node(
    "initialize",
    initialize_node
)

builder.add_node(
    "permission",
    permission_node
)

builder.add_node(
    "vision",
    vision_node
)

builder.add_node(
    "memory",
    memory_node
)

builder.add_node(
    "save",
    save_node
)


builder.add_edge(
    START,
    "initialize"
)


builder.add_conditional_edges(

    "initialize",

    route_command,

    {

        "permission": "permission",

        "vision": "vision",

        "memory": "memory"
    }
)


builder.add_edge(
    "vision",
    "save"
)

builder.add_edge(
    "memory",
    "save"
)

builder.add_edge(
    "save",
    END
)

builder.add_edge(
    "permission",
    END
)


vision_memory_graph = builder.compile()


def run_vision_memory_agent(

    command,

    image_path=None,

    image_approved=False,

    use_memory=False,

    save_conversation=False
):

    if not command.strip():

        return {

            "status": "error",

            "error": "Enter a command."
        }

    try:

        return vision_memory_graph.invoke({

            "command": command,

            "image_path": image_path,

            "image_approved": image_approved,

            "use_memory": use_memory,

            "save_conversation": save_conversation
        })

    except Exception as error:

        return {

            "status": "error",

            "error": type(error).__name__
        }