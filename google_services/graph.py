from typing import TypedDict

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from google_services.planner import (
    understand_command
)

from google_services.youtube import YouTubeAgent

from google_services.gmail import GmailAgent

from google_services.email_ai import generate_email


class GoogleState(TypedDict, total=False):

    command: str

    request: dict

    videos: list[dict]

    emails: list[dict]

    draft: str

    status: str

    error: str


def planner_node(state):

    request = understand_command(
        state["command"]
    )

    return {
        "request": request
    }


def route_command(state):

    request = state["request"]

    if request["action"] == "open":

        return "launch"

    if request["application"] == "youtube":

        return "youtube"

    if request["action"] == "draft":

        return "draft"

    return "gmail"


def launch_node(state):

    return {
        "status": "awaiting_launch_confirmation"
    }


def youtube_node(state):

    request = state["request"]

    if request["action"] != "search":

        raise ValueError(
            "Unsupported YouTube action."
        )

    agent = YouTubeAgent()

    videos = agent.search_videos(

        request["query"],

        request["max_results"]
    )

    return {

        "videos": videos,

        "status": "videos_ready"
    }


def gmail_node(state):

    request = state["request"]

    # Do not access Gmail until the user approves.

    return {
        "status": "awaiting_gmail_permission"
    }


def fetch_emails(request):

    agent = GmailAgent()

    action = request["action"]

    limit = request["max_results"]

    if action == "unread":

        return agent.unread_emails(limit)

    if action == "latest":

        return agent.latest_emails(limit)

    if action in [
        "search",
        "summarize",
        "reply"
    ]:

        return agent.search_emails(

            request["query"] or "in:inbox",

            limit
        )

    raise ValueError(
        "Unsupported Gmail action."
    )


def draft_node(state):

    request = state["request"]

    if not request["topic"].strip():

        raise ValueError(
            "Provide an email topic."
        )

    draft = generate_email(

        request["topic"],

        request["tone"],

        request["language"]
    )

    return {

        "draft": draft,

        "status": "draft_ready"
    }


builder = StateGraph(GoogleState)

builder.add_node("planner", planner_node)

builder.add_node("youtube", youtube_node)

builder.add_node("gmail", gmail_node)

builder.add_node("draft", draft_node)

builder.add_node("launch", launch_node)


builder.add_edge(START, "planner")


builder.add_conditional_edges(

    "planner",

    route_command,

    {

        "youtube": "youtube",

        "gmail": "gmail",

        "draft": "draft",

        "launch": "launch"
    }
)


builder.add_edge("youtube", END)

builder.add_edge("gmail", END)

builder.add_edge("draft", END)

builder.add_edge("launch", END)


google_graph = builder.compile()


def run_google_agent(command):

    if not command.strip():

        return {

            "status": "error",

            "error": "Enter a command."
        }

    try:

        return google_graph.invoke({

            "command": command
        })

    except Exception as error:

        return {

            "status": "error",

            "error": type(error).__name__
        }