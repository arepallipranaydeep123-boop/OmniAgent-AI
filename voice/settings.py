from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

AUDIO_DIR = BASE_DIR / "audio"

AUDIO_DIR.mkdir(
    parents=True,
    exist_ok=True
)


WHISPER_MODEL = "base"

DEVICE = "cpu"

COMPUTE_TYPE = "int8"

SAMPLE_RATE = 16000

CHANNELS = 1

RECORD_SECONDS = 5


LANGUAGES = {
    "en": "English",
    "te": "Telugu",
    "hi": "Hindi"
}


VOICES = {
    "en": "en-IN-NeerjaNeural",
    "te": "te-IN-ShrutiNeural",
    "hi": "hi-IN-SwaraNeural"
}