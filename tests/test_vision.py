from pathlib import Path

from vision.capture import capture_android

from vision.analyzer import analyze_screenshot


if __name__ == "__main__":

    path = capture_android()

    print("Screenshot:", path)

    question = input(

        "What do you want to know "
        "about this screen? "
    )

    permission = input(

        "After reviewing the screenshot, "
        "allow sending it to Groq? (y/n): "
    )

    try:

        if permission.lower() == "y":

            result = analyze_screenshot(

                path,

                question
            )

            print("\nAI Vision Analysis:\n")

            print(result)

        else:

            print("Analysis cancelled.")

    finally:

        Path(path).unlink(
            missing_ok=True
        )