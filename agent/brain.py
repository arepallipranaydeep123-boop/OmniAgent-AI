from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL

client = Groq(api_key=GROQ_API_KEY)

SYSTEM_PROMPT = """
You are OmniAgent AI, a universal personal AI assistant.

Your responsibilities:
1. Understand user commands.
2. Identify the requested application.
3. Help users plan tasks.
4. Respond in English, Telugu or Hindi based on
   the user's language.
5. Ask for clarification when details are missing.

Target applications:
- Swiggy
- Zomato
- BookMyShow
- Instagram
- WhatsApp
- Amazon
- Flipkart
- YouTube
- Gmail
- Google Maps

Important rules:
- Never claim that an order, booking or payment
  has been completed.
- You currently have no direct application access.
- Always require confirmation before transactions,
  sending messages or publishing content.
- Never request passwords, OTPs or payment PINs.
"""


def ask_ai(user_command, history=None):

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    if history:
        messages.extend(history)

    messages.append({
        "role": "user",
        "content": user_command
    })

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        temperature=0.3,
        max_completion_tokens=1024
    )

    return response.choices[0].message.content