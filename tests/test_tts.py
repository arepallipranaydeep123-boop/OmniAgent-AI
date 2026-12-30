from voice.text_to_speech import (
    generate_speech
)


messages = {

    "en": "Hello, I am OmniAgent AI.",

    "te": "నమస్కారం, నేను ఓమ్నీ ఏజెంట్ ఏఐ.",

    "hi": "नमस्ते, मैं ओम्नी एजेंट एआई हूँ।"
}


for language, text in messages.items():

    try:

        path = generate_speech(
            text,
            language
        )

        print(language, path)

    except Exception as error:

        print(language, str(error))