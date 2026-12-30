from adapters.registry import get_app, normalize_app
from adapters.web_adapter import WebAdapter
from adapters.android_adapter import AndroidAdapter
from security.permissions import can_execute
from tools.gmail import read_recent_emails


def get_adapter(application, mode="web"):

    if mode == "android":
        return AndroidAdapter(application)

    config = get_app(application)

    if config is None:
        return None

    return WebAdapter(config)


def execute_task(task, approved=False, mode="web"):

    application = normalize_app(
        task.get("application", "")
    )

    action = task.get("action", "other").lower()

    if application == "gmail" and action == "read":

        if not approved:

            return {
                "status": "awaiting_approval",
                "application": "Gmail",
                "action": action
            }

        details = task.get("details") or {}
        query = (
            task.get("query")
            or details.get("query")
            or "in:inbox"
        )

        return {
            "application": "Gmail",
            "status": "read_completed",
            **read_recent_emails(query=query)
        }

    adapter = get_adapter(application, mode)

    if adapter is None:
        return {
            "status": "unsupported",
            "application": application
        }

    if not can_execute(action):
        return adapter.prepare(task)

    if not approved:
        return {
            "status": "awaiting_approval",
            "application": application,
            "action": action
        }

    if action == "open":
        return adapter.open_app()

    if action == "search":
        return adapter.search(
            task.get("query") or ""
        )

    return {
        "status": "unsupported_action"
    }


def execute_plan(plan, approved=False, mode="web"):

    results = []

    for index, task in enumerate(
        plan.get("tasks", [])[:10], start=1
    ):

        try:

            result = execute_task(
                task,
                approved=approved,
                mode=mode
            )

        except Exception as error:

            result = {
                "status": "error",
                "message": str(error)
            }

        result["task_number"] = index

        results.append(result)

    return results