import json

from agent.multi_planner import (
    create_multi_plan
)

from agent.execution_graph import (
    run_execution
)

from agent.graph import run_agent


def main():

    print("=" * 50)

    print("      OMNIAGENT AI - DAY 3")

    print("      Advanced Application Router")

    print("=" * 50)

    print("Type exit to stop.\n")

    while True:

        command = input(
            "\nYou: "
        ).strip()

        if command.lower() in [
            "exit",
            "quit"
        ]:

            print("OmniAgent: Goodbye!")

            break

        if not command:
            continue

        try:

            plan = create_multi_plan(command)

            if not plan.get("tasks"):

                result = run_agent(command)

                print(
                    "OmniAgent:",
                    result.get("final_response")
                )

                continue

            print("\nGenerated Task Plan:")

            print(
                json.dumps(
                    plan,
                    indent=4,
                    ensure_ascii=False
                )
            )

            approval = input(
                "\nApprove website launching? (y/n): "
            ).strip().lower()

            if approval != "y":

                print("Execution cancelled.")

                continue

            result = run_execution(
                plan,
                approved=True
            )

            print("\nExecution Results:")

            print(
                json.dumps(
                    result["results"],
                    indent=4,
                    ensure_ascii=False
                )
            )

            print(
                "\nWorkflow status:",
                result["status"]
            )

        except Exception as error:

            print(
                "Error:",
                type(error).__name__
            )


if __name__ == "__main__":
    main()