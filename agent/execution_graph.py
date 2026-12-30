from memory.database import initialize_database

from memory.history import log_task
from typing import TypedDict, Any

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from agent.router import execute_task
from agent.multi_planner import MultiTaskPlan


class ExecutionState(TypedDict, total=False):

    plan: dict[str, Any]

    approved: bool

    browser_mode: bool

    mode: str

    current_index: int

    results: list[dict]

    status: str


def initialize_node(state: ExecutionState):

    validated_plan = (
        MultiTaskPlan.model_validate(
            state["plan"]
        ).model_dump()
    )

    return {
        "plan": validated_plan,
        "current_index": 0,
        "results": [],
        "status": "started"
    }


def route_next(state: ExecutionState):

    tasks = state["plan"].get(
        "tasks", []
    )

    index = state.get(
        "current_index", 0
    )

    if index >= len(tasks):
        return "finish"

    return "execute"


def execute_node(state: ExecutionState):

    index = state["current_index"]

    task = state["plan"]["tasks"][index]

    try:

        result = execute_task(
            task,
            approved=state.get("approved", False),
            mode=state.get("mode", "web")
        )

    except Exception as error:

        result = {
            "status": "error",
            "message": str(error)
        }

    try:

        initialize_database()

        log_task(
            application=task.get(
                "application",
                "unknown"
            ),
            action=task.get(
                "action",
                "unknown"
            ),
            status=result.get(
                "status",
                "unknown"
            )
        )

    except Exception as error:

        result["logging_error"] = (
            f"{type(error).__name__}: {error}"
        )

    result["task_number"] = index + 1

    return {
        "results": state.get("results", []) + [result],
        "current_index": index + 1,
        "status": "processing"
    }


def finish_node(state: ExecutionState):

    return {
        "status": "finished"
    }


def build_execution_graph():

    workflow = StateGraph(ExecutionState)

    workflow.add_node(
        "initialize",
        initialize_node
    )

    workflow.add_node(
        "execute",
        execute_node
    )

    workflow.add_node(
        "finish",
        finish_node
    )

    workflow.add_edge(
        START,
        "initialize"
    )

    workflow.add_conditional_edges(
        "initialize",
        route_next,
        {
            "execute": "execute",
            "finish": "finish"
        }
    )

    workflow.add_conditional_edges(
        "execute",
        route_next,
        {
            "execute": "execute",
            "finish": "finish"
        }
    )

    workflow.add_edge(
        "finish",
        END
    )

    return workflow.compile()


execution_graph = build_execution_graph()


def run_execution(
    plan,
    approved=False,
    mode="web"
):

    return execution_graph.invoke(
        {
            "plan": plan,
            "approved": approved,
            "mode": mode
        },
        config={"recursion_limit": 30}
    )
