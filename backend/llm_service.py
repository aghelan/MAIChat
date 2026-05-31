import os
from typing import Generator, List

from dotenv import load_dotenv
from google import genai

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "gemini-2.5-flash")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is missing. Please add it to your .env file.")

client = genai.Client(api_key=GEMINI_API_KEY)


def build_prompt(chat_history: List, user_message: str) -> str:
    """
    Builds a conversation-aware prompt using previous chat history.
    This allows the LLM to understand earlier questions in the same session.
    """

    system_instruction = """
You are MAIChat, a helpful AI assistant built for a Maistorage AI Engineer technical assessment.
Answer clearly, accurately, and professionally.
Use the previous conversation context when relevant.
If the user asks about previous messages, refer to the conversation history.
"""

    conversation_text = ""

    for msg in chat_history:
        conversation_text += f"{msg.role.upper()}: {msg.content}\n"

    prompt = f"""
{system_instruction}

Conversation History:
{conversation_text}

Current User Message:
USER: {user_message}

ASSISTANT:
"""

    return prompt


def stream_gemini_response(chat_history: List, user_message: str) -> Generator[str, None, None]:
    """
    Streams Gemini response chunk by chunk.
    FastAPI will return these chunks to the frontend.
    """

    prompt = build_prompt(chat_history, user_message)

    response_stream = client.models.generate_content_stream(
        model=LLM_MODEL,
        contents=prompt
    )

    for chunk in response_stream:
        if chunk.text:
            yield chunk.text