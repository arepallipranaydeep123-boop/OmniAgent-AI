from typing import TypedDict

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from voice.speech_to_text import (
    transcribe_audio
)

from voice.assistant import (

    understand_voice_command,

    generate_response,

    confirmation_message
)

from agent.execution_graph import (
    run_execution
)


class VoiceState(TypedDict, total=False):

    audio_path: str

    language: str

    forced_language: str | None

    transcript: str

    plan: dict

    response: str

    status: str

    error: str


def transcription_node(state):

    result = transcribe_audio(

        state["audio_path"],

        state.get("forced_language")
    )

    if not result["text"]:

        return {

            "status": "no_speech_detected",

            "transcript": "",

            "response": (
                "No speech detected. "
                "Please try again."
            )
        }

    return {

        "transcript": result["text"],

        "language": result["language"],

        "status": "transcribed"
    }


def route_transcription(state):

    if state["status"] == "no_speech_detected":

        return "finish"

    return "planner"


def planner_node(state):

    plan = understand_voice_command(

        state["transcript"]
    )

    return {

        "plan": plan,

        "status": "planned"
    }


def route_plan(state):

    tasks = state["plan"].get(
        "tasks", []
    )

    if tasks:

        return "confirmation"

    return "chat"


def confirmation_node(state):

    return {

        "response": confirmation_message(

            state.get("language", "en")
        ),

        "status": "awaiting_confirmation"
    }


def chat_node(state):

    response = generate_response(

        state["transcript"],

        state.get("language", "en")
    )

    return {

        "response": response,

        "status": "completed"
    }


builder = StateGraph(VoiceState)


builder.add_node(
    "transcribe",
    transcription_node
)

builder.add_node(
    "planner",
    planner_node
)

builder.add_node(
    "confirmation",
    confirmation_node
)

builder.add_node(
    "chat",
    chat_node
)


builder.add_edge(
    START,
    "transcribe"
)


builder.add_conditional_edges(

    "transcribe",

    route_transcription,

    {
        "planner": "planner",
        "finish": END
    }
)


builder.add_conditional_edges(

    "planner",

    route_plan,

    {
        "confirmation": "confirmation",
        "chat": "chat"
    }
)


builder.add_edge(
    "confirmation",
    END
)

builder.add_edge(
    "chat",
    END
)


voice_graph = builder.compile()


def run_voice_agent(
    audio_path,
    language=None
):

    try:

        return voice_graph.invoke({

            "audio_path": audio_path,

            "forced_language": language
        })

    except Exception as error:

        return {

            "status": "error",

            "error": type(error).__name__
        }


def execute_voice_plan(
    plan,
    approved=False,
    mode="web"
):

    if not approved:

        return {
            "status": "cancelled"
        }

    if mode not in ("web", "android"):

        raise ValueError(
            "Unsupported execution mode."
        )

    return run_execution(

        plan,

        approved=True,

        mode=mode
    )