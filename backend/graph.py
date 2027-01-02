from typing import TypedDict

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from backend.schemas import RouteDecision

from backend.router import classify_command

from backend.services import prepare_application_action


class AgentState(TypedDict, total=False):

    command: str

    language: str

    user_id: str | None

    route: RouteDecision

    result: dict


def router_node(state: AgentState):

    route = classify_command(

        command=state["command"],

        language=state.get(
            "language",
            "auto"
        )
    )

    return {
        "route": route
    }


def select_next_node(state: AgentState):

    route = state["route"]

    if (
        route.application == "chat"
        and route.intent == "chat"
    ):

        return "chat"

    return "application"


def chat_node(state: AgentState):

    route = state["route"]

    return {

        "result": {

            "status": "answered",

            "message": route.reply,

            "requires_confirmation": False,

            "client_action": None,

            "data": {}

        }

    }


def application_node(state: AgentState):

    result = prepare_application_action(
        state["route"],
        user_id=state.get("user_id"),
        command=state["command"]
    )

    return {
        "result": result
    }


builder = StateGraph(AgentState)

builder.add_node(
    "router",
    router_node
)

builder.add_node(
    "chat",
    chat_node
)

builder.add_node(
    "application",
    application_node
)

builder.add_edge(
    START,
    "router"
)

builder.add_conditional_edges(

    "router",

    select_next_node,

    {
        "chat": "chat",
        "application": "application"
    }
)

builder.add_edge(
    "chat",
    END
)

builder.add_edge(
    "application",
    END
)

agent = builder.compile()


def run_command(
    command: str,
    language: str = "auto",
    user_id: str | None = None
):

    return agent.invoke({

        "command": command,

        "language": language,

        "user_id": user_id

    })