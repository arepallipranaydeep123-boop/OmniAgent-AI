import json

from datetime import datetime
from langchain_core.tools import tool


@tool
def get_current_datetime() -> str:
    """Return the current local date and time."""

    now = datetime.now().astimezone()

    return now.isoformat()


@tool
def calculator(
    a: float,
    b: float,
    operation: str
) -> str:
    """Perform add, subtract, multiply or divide operations."""

    operation = operation.lower().strip()

    if operation == "add":
        result = a + b

    elif operation == "subtract":
        result = a - b

    elif operation == "multiply":
        result = a * b

    elif operation == "divide":

        if b == 0:
            return "Error: Cannot divide by zero."

        result = a / b

    else:
        return "Unsupported operation."

    return str(result)


@tool
def check_budget(
    budget: float,
    estimated_cost: float
) -> str:
    """Check whether an estimated cost fits the user's budget."""

    if budget < 0 or estimated_cost < 0:
        return "Budget and cost must be non-negative."

    remaining = budget - estimated_cost

    result = {
        "budget": budget,
        "estimated_cost": estimated_cost,
        "remaining": round(remaining, 2),
        "within_budget": remaining >= 0
    }

    return json.dumps(result, indent=2)