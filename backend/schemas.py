from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    session_id: str = Field(
        default="default-session",
        description="Unique ID for the chat session"
    )
    message: str = Field(
        ...,
        min_length=1,
        description="User message to send to the LLM"
    )