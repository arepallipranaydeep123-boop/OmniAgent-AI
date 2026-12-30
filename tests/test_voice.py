from voice.recorder import record_audio

from voice.graph import (
    run_voice_agent,
    execute_voice_plan
)

from voice.text_to_speech import (
    generate_speech
)


if __name__ == "__main__":

    input("Press Enter to speak...")

    audio = record_audio(duration=5)

    result = run_voice_agent(audio)

    print("\nTranscript:")

    print(result.get("transcript"))

    print("\nResult:")

    print(result)

    if result.get("status") == (
        "awaiting_confirmation"
    ):

        print("\nPlan:")

        print(result["plan"])

        approval = input(
            "Approve execution? (y/n): "
        )

        if approval.lower() == "y":

            execution = execute_voice_plan(

                result["plan"],

                approved=True,

                mode="web"
            )

            print(execution)

    response = result.get("response", "")

    if response:

        permission = input(
            "Use online text-to-speech? (y/n): "
        )

        if permission.lower() == "y":

            path = generate_speech(

                response,

                result.get("language", "en")
            )

            print("Speech saved:", path)