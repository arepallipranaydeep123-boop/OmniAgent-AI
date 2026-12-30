import json

from social.graph import run_instagram_agent


while True:

    command = input(
        "\nEnter Instagram command: "
    )

    if command.lower() in [
        "exit", "quit"
    ]:

        break

    result = run_instagram_agent(command)

    print(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        )
    )