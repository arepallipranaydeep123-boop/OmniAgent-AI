import json

from agent.graph import run_agent


command = input(
    "Enter your command: "
)

result = run_agent(command)

print("\n===== AGENT RESULT =====")

print(
    "Status:",
    result.get("status")
)

print("\nTask Plan:")

print(
    json.dumps(
        result.get("plan", {}),
        indent=4,
        ensure_ascii=False
    )
)

print("\nAI Response:")

print(
    result.get("final_response")
)

print("\nTool Execution History:")

for message in result.get("messages", []):

    if message.type == "tool":

        print(
            "Tool:",
            message.name
        )

        print(
            "Result:",
            message.content
        )