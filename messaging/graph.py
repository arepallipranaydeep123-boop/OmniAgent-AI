from typing import TypedDict

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from messaging.planner import (
    understand_whatsapp_command
)

from messaging.contacts import search_contacts

from messaging.generator import generate_message


class WhatsAppState(TypedDict, total=False):

    command: str

    request: dict

    contacts: list[dict]

    content: dict

    status: str

    error: str


def planner_node(state):

    try:

        request = understand_whatsapp_command(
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

    return "contacts"


def launch_node(state):

    return {
        "status": "awaiting_launch_confirmation"
    }


def contacts_node(state):

    try:

        recipient = state["request"]["recipient"]

        contacts = search_contacts(recipient)

        return {
            "contacts": contacts,
            "status": "contacts_checked"
        }

    except Exception as error:

        return {
            "status": "error",
            "error": str(error)
        }


def route_after_contacts(state):

    if state.get("status") == "error":

        return "finish"

    return "generate"


def generate_node(state):

    try:

        content = generate_message(
            state["request"]
        )

        return {
            "content": content,
            "status": "message_ready"
        }

    except Exception as error:

        return {
            "status": "error",
            "error": str(error)
        }


def finish_node(state):

    return {}


builder = StateGraph(WhatsAppState)

builder.add_node("planner", planner_node)

builder.add_node("contacts", contacts_node)

builder.add_node("generate", generate_node)

builder.add_node("launch", launch_node)

builder.add_node("finish", finish_node)


builder.add_edge(START, "planner")


builder.add_conditional_edges(

    "planner",

    route_command,

    {
        "contacts": "contacts",
        "launch": "launch",
        "finish": "finish"
    }
)


builder.add_conditional_edges(

    "contacts",

    route_after_contacts,

    {
        "generate": "generate",
        "finish": "finish"
    }
)


builder.add_edge("generate", END)

builder.add_edge("launch", END)

builder.add_edge("finish", END)


whatsapp_graph = builder.compile()


def run_whatsapp_agent(command):

    if not command.strip():

        return {
            "status": "error",
            "error": "Enter a WhatsApp command."
        }

    return whatsapp_graph.invoke({
        "command": command
    })