from voice.recorder import (
    list_microphones,
    record_audio
)


if __name__ == "__main__":

    print("Available microphones:")

    for microphone in list_microphones():

        print(microphone)

    input("\nPress Enter to start recording...")

    path = record_audio(duration=5)

    print("Audio saved:", path)