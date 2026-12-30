import json

from messaging.graph import run_whatsapp_agent


if __name__ == "__main__":

    while True:

        command = input(
            "\nEnter WhatsApp command: "
        )

        if command.lower() in [
            "exit", "quit"
        ]:

            break

        result = run_whatsapp_agent(command)

        print(
            json.dumps(
                result,
                indent=4,
                ensure_ascii=False
            )
        )