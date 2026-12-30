import sounddevice as sd

from scipy.io.wavfile import write

from uuid import uuid4

from voice.settings import (
    AUDIO_DIR,
    SAMPLE_RATE,
    CHANNELS,
    RECORD_SECONDS
)


def list_microphones():

    devices = sd.query_devices()

    microphones = []

    for index, device in enumerate(devices):

        if device["max_input_channels"] > 0:

            microphones.append({
                "index": index,
                "name": device["name"]
            })

    return microphones


def record_audio(
    duration=RECORD_SECONDS,
    device=None
):

    if not 1 <= duration <= 30:

        raise ValueError(
            "Duration must be between 1 and 30 seconds."
        )

    filename = AUDIO_DIR / (
        f"recording_{uuid4().hex}.wav"
    )

    print("Recording started... Speak now!")

    recording = sd.rec(

        int(duration * SAMPLE_RATE),

        samplerate=SAMPLE_RATE,

        channels=CHANNELS,

        dtype="int16",

        device=device
    )

    sd.wait()

    write(
        str(filename),
        SAMPLE_RATE,
        recording
    )

    print("Recording completed.")

    return str(filename)