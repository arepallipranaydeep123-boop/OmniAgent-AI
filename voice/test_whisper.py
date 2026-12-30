from voice.recorder import record_audio

from voice.speech_to_text import (
    transcribe_audio
)


if __name__ == "__main__":

    input("Press Enter and speak...")

    audio = record_audio(duration=5)

    result = transcribe_audio(audio)

    print("\nRecognized Text:")

    print(result["text"])

    print("\nDetected Language:")

    print(result["language_name"])

    print("\nComplete Result:")

    print(result)