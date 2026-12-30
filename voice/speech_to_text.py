from pathlib import Path

from functools import lru_cache

from faster_whisper import WhisperModel

from voice.settings import (
    WHISPER_MODEL,
    DEVICE,
    COMPUTE_TYPE,
    LANGUAGES
)


@lru_cache(maxsize=1)
def load_whisper():

    return WhisperModel(

        WHISPER_MODEL,

        device=DEVICE,

        compute_type=COMPUTE_TYPE,

        cpu_threads=4
    )


def transcribe_audio(
    audio_path,
    language=None
):

    path = Path(audio_path)

    if not path.exists():

        raise FileNotFoundError(
            "Audio file not found."
        )

    if language not in (
        None, "en", "te", "hi"
    ):

        raise ValueError(
            "Unsupported language."
        )

    model = load_whisper()

    segments, info = model.transcribe(

        str(path),

        language=language,

        task="transcribe",

        beam_size=3,

        vad_filter=True,

        condition_on_previous_text=False
    )

    text_parts = []

    for segment in segments:

        text_parts.append(
            segment.text.strip()
        )

    text = " ".join(text_parts).strip()

    return {

        "text": text,

        "language": info.language,

        "language_name": LANGUAGES.get(
            info.language,
            info.language
        ),

        "language_probability": round(
            info.language_probability,
            3
        ),

        "status": (
            "success"
            if text
            else "no_speech_detected"
        )
    }