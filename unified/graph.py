from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from unified.router import classify_command, MODULES


class UnifiedState(TypedDict, total=False):

    command: str
    selected_module: str
    module: str

    use_memory: bool
    save_conversation: bool

    intent: dict
    result: dict

    status: str
    error: str


def router_node(state):

    selected = state.get(
        "selected_module", "auto"
    )

    if selected == "auto":

        intent = classify_command(
            state["command"]
        )

    else:

        if selected not in MODULES:
            raise ValueError("Unsupported module.")

        intent = {
            "module": selected,
            "reason": "Module selected by user"
        }

    return {
        "module": intent["module"],
        "intent": intent
    }


def route_module(state):

    return state["module"]


# FOOD AGENT

def food_node(state):

    from food.graph import run_food_agent

    return {
        "result": run_food_agent(
            state["command"]
        )
    }


# MOVIE AGENT

def movies_node(state):

    from movies.graph import run_movie_agent

    return {
        "result": run_movie_agent(
            state["command"]
        )
    }


# INSTAGRAM AGENT

def instagram_node(state):

    from social.graph import run_instagram_agent

    return {
        "result": run_instagram_agent(
            state["command"]
        )
    }


# WHATSAPP AGENT

def whatsapp_node(state):

    from messaging.graph import run_whatsapp_agent

    return {
        "result": run_whatsapp_agent(
            state["command"]
        )
    }


# SHOPPING AGENT

def shopping_node(state):

    from shopping.graph import run_shopping_agent

    return {
        "result": run_shopping_agent(
            state["command"]
        )
    }


# YOUTUBE AND GMAIL AGENT

def google_node(state):

    from google_services.graph import run_google_agent

    return {
        "result": run_google_agent(
            state["command"]
        )
    }


# GENERAL APPLICATION CONTROL

def app_control_node(state):

    from agent.multi_planner import create_multi_plan

    plan = create_multi_plan(
        state["command"]
    )

    return {
        "result": {
            "status": "awaiting_confirmation",
            "plan": plan
        }
    }


# PERSONALIZED GENERAL CHAT

def chat_node(state):

    from memory.database import initialize_database

    from memory.assistant import personalized_response

    from memory.history import save_message

    initialize_database()

    response = personalized_response(
        state["command"],
        use_memory=state.get("use_memory", False)
    )

    if state.get("save_conversation", False):

        save_message(
            "user",
            state["command"]
        )

        save_message(
            "assistant",
            response
        )

    return {
        "result": {
            "status": "completed",
            "response": response
        }
    }


def finish_node(state):

    result = state.get("result", {})

    return {
        "status": result.get(
            "status", "completed"
        )
    }


builder = StateGraph(UnifiedState)

builder.add_node("classify", router_node)

builder.add_node("food", food_node)
builder.add_node("movies", movies_node)
builder.add_node("instagram", instagram_node)
builder.add_node("whatsapp", whatsapp_node)
builder.add_node("shopping", shopping_node)
builder.add_node("google", google_node)
builder.add_node("app_control", app_control_node)
builder.add_node("chat", chat_node)

builder.add_node("finish", finish_node)

builder.add_edge(START, "classify")

builder.add_conditional_edges(
    "classify",
    route_module,
    {
        module: module
        for module in MODULES
    }
)

for module in MODULES:

    builder.add_edge(
        module,
        "finish"
    )

builder.add_edge("finish", END)

unified_graph = builder.compile()


def run_unified_agent(
    command,
    selected_module="auto",
    use_memory=False,
    save_conversation=False
):

    command = command.strip()

    if not command:

        return {
            "status": "error",
            "error": "Enter a command."
        }

    try:

        return unified_graph.invoke(
            {
                "command": command,
                "selected_module": selected_module,
                "use_memory": use_memory,
                "save_conversation": save_conversation
            }
        )

    except Exception as error:

        return {
            "status": "error",
            "error": type(error).__name__,
            "message": "Check the selected module and configuration."
        }