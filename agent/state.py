from typing import Annotated, TypedDict, Any
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict, total=False):

    messages: Annotated[
        list[BaseMessage],
        add_messages
    ]

    user_command: str

    plan: dict[str, Any]

    application: str

    action: str

    requires_confirmation: bool

    final_response: str

    status: str

    error: str