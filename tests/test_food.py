import json

from food.graph import run_food_agent


while True:

    command = input(
        "\nEnter food command: "
    )

    if command.lower() in ["exit", "quit"]:

        break

    result = run_food_agent(command)

    print(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        )
    )