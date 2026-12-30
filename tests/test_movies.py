import json

from movies.graph import run_movie_agent


while True:

    command = input(
        "\nEnter movie command: "
    )

    if command.lower() in ["exit", "quit"]:

        break

    result = run_movie_agent(command)

    print(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        )
    )