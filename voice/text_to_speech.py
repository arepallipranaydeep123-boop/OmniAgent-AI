import asyncio
import pyttsx3
import edge_tts

from uuid import uuid4

from voice.settings import (
    AUDIO_DIR,
    VOICES
)


def speak_offline(text):

    if not text.strip():

        return

    engine = pyttsx3.init()

    engine.setProperty("rate", 165)

    engine.setProperty("volume", 1.0)

    engine.say(text)

    engine.runAndWait()

    engine.stop()


async def generate_speech_async(
    text,
    language="en"
):

    if not text.strip():

        raise ValueError("Text is empty.")

    voice = VOICES.get(
        language,
        VOICES["en"]
    )

    filename = AUDIO_DIR / (
        f"response_{uuid4().hex}.mp3"
    )

    communicate = edge_tts.Communicate(

        text=text[:3000],

        voice=voice,

        rate="+0%",

        volume="+0%"
    )

    await communicate.save(
        str(filename)
    )

    return str(filename)


def generate_speech(
    text,
    language="en"
):

    return asyncio.run(

        generate_speech_async(
            text,
            language
        )
    )