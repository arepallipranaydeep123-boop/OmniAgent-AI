from langchain_core.messages import HumanMessage

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from langgraph.prebuilt import (
    ToolNode,
    tools_condition
)

from agent.state import AgentState

from agent.nodes import (
    TOOLS,
    planner_node,
    route_command,
    chat_node,
    agent_node,
    unsupported_node,
    error_node,
    final_node
)


def build_graph():

    workflow = StateGraph(AgentState)

    # Register nodes

    workflow.add_node(
        "planner",
        planner_node
    )

    workflow.add_node(
        "chat",
        chat_node
    )

    workflow.add_node(
        "agent",
        agent_node
    )

    workflow.add_node(
        "tools",
        ToolNode(TOOLS)
    )

    workflow.add_node(
        "unsupported",
        unsupported_node
    )

    workflow.add_node(
        "error",
        error_node
    )

    workflow.add_node(
        "final",
        final_node
    )

    # Starting point

    workflow.add_edge(
        START,
        "planner"
    )

    # Conditional application routing

    workflow.add_conditional_edges(
        "planner",
        route_command,
        {
            "chat": "chat",
            "agent": "agent",
            "unsupported": "unsupported",
            "error": "error"
        }
    )

    # AI tool selection

    workflow.add_conditional_edges(
        "agent",
        tools_condition,
        {
            "tools": "tools",
            END: "final"
        }
    )

    # Return tool results to AI

    workflow.add_edge(
        "tools",
        "agent"
    )

    # Ending points

    workflow.add_edge("chat", END)

    workflow.add_edge("unsupported", END)

    workflow.add_edge("error", END)

    workflow.add_edge("final", END)

    return workflow.compile()


graph = build_graph()


def run_agent(command: str):

    if not command.strip():

        return {
            "status": "error",
            "final_response":
                "Please enter a command."
        }

    initial_state = {
        "messages": [
            HumanMessage(content=command)
        ],
        "user_command": command,
        "status": "started"
    }

    try:

        result = graph.invoke(
            initial_state,
            config={
                "recursion_limit": 12
            }
        )

        return result

    except Exception as error:

        return {
            "status": "error",
            "error": type(error).__name__,
            "final_response":
                "Agent execution failed."
        }