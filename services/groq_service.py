from groq import Groq
from config import Config


def get_groq_client():
    if not Config.GROQ_API_KEY:
        raise ValueError("Groq API key is missing")

    return Groq(
        api_key=Config.GROQ_API_KEY,
        timeout=30.0,
        max_retries=2
    )


def test_groq_connection():
    client = get_groq_client()

    response = client.chat.completions.create(
        model=Config.GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are ScamShield AI, a digital fraud prevention assistant."
            },
            {
                "role": "user",
                "content": "Explain phishing in one simple sentence."
            }
        ],
        temperature=0.2,
        max_completion_tokens=512
    )

    return response.choices[0].message.content