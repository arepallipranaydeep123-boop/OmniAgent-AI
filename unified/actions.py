import inspect

from memory.database import initialize_database
from memory.history import log_task

from adapters.registry import get_app

from automation.android_registry import get_package


def record_action(application, action, result):

    try:

        initialize_database()

        log_task(
            application,
            action,
            result.get("status", "unknown")
        )

    except Exception:

        # Do not repeat an external action
        # just because logging failed.
        pass


def launch_application(
    application,
    mode="web",
    approved=False
):

    if not approved:

        return {
            "status": "approval_required"
        }

    if mode == "android":

        if not get_package(application):
            raise ValueError("Unsupported Android app.")

        from adapters.android_adapter import AndroidAdapter

        result = AndroidAdapter(
            application
        ).open_app()

    elif mode == "web":

        config = get_app(application)

        if config is None:
            raise ValueError("Unsupported website.")

        from adapters.web_adapter import WebAdapter

        result = WebAdapter(config).open_app()

    else:

        raise ValueError("Invalid execution mode.")

    record_action(
        application,
        "open",
        result
    )

    return result


def execute_application_plan(
    plan,
    mode="web",
    approved=False
):

    if not approved:

        return {
            "status": "approval_required"
        }

    if mode not in ("web", "android"):

        raise ValueError("Invalid execution mode.")

    from agent.execution_graph import run_execution

    parameters = inspect.signature(
        run_execution
    ).parameters

    # Compatible with the later Day 5 code.

    if "mode" in parameters:

        return run_execution(
            plan,
            approved=True,
            mode=mode
        )

    # Compatible with the earlier
    # Day 5 execution graph.

    if "android_mode" in parameters:

        return run_execution(
            plan,
            approved=True,
            browser_mode=False,
            android_mode=(mode == "android")
        )

    if mode == "android":

        raise RuntimeError(
            "Android execution is not configured."
        )

    return run_execution(
        plan,
        approved=True
    )