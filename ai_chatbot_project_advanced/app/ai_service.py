import os
from openai import OpenAI

MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini")
SYSTEM_PROMPT = (
    "You are a helpful customer support assistant. "
    "Be concise, friendly, and practical. "
    "If you are unsure, say so clearly."
)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_reply(conversation_messages: list[dict]) -> str:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + conversation_messages

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        temperature=0.4,
    )
    return response.choices[0].message.content
