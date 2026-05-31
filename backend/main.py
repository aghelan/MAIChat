from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware

from schemas import ChatRequest
from database import init_db, save_message, get_chat_history, clear_chat_history
from llm_service import stream_gemini_response

app = FastAPI(
    title="MAIChat API",
    description="Streaming LLM Chat Interface with Database-Backed Session Memory",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event():
    init_db()


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "message": "MAIChat backend is running"
    }


@app.delete("/chat/{session_id}")
def clear_chat(session_id: str):
    clear_chat_history(session_id)

    return {
        "status": "success",
        "message": f"Chat history cleared for session_id: {session_id}"
    }


@app.post("/chat/stream")
def chat_stream(request: ChatRequest):
    user_message = request.message.strip()

    if not user_message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    session_id = request.session_id

    save_message(
        session_id=session_id,
        role="user",
        content=user_message
    )

    chat_history = get_chat_history(
        session_id=session_id,
        limit=10
    )

    def response_generator():
        assistant_response = ""

        try:
            for chunk in stream_gemini_response(chat_history, user_message):
                if chunk:
                    assistant_response += chunk
                    yield chunk

            if assistant_response.strip():
                save_message(
                    session_id=session_id,
                    role="assistant",
                    content=assistant_response
                )
            else:
                fallback_message = (
                    "MAIChat did not receive a valid response from the LLM. "
                    "Please try again."
                )
                yield fallback_message

                save_message(
                    session_id=session_id,
                    role="assistant",
                    content=fallback_message
                )

        except Exception as error:
            error_text = str(error)

            if "429" in error_text or "RESOURCE_EXHAUSTED" in error_text:
                friendly_error = (
                    "MAIChat is currently receiving too many requests from the Gemini API free tier. "
                    "Please wait for a short while and try again."
                )

            elif "API key not valid" in error_text or "INVALID_ARGUMENT" in error_text:
                friendly_error = (
                    "The Gemini API key is invalid or not configured correctly. "
                    "Please check the backend .env file."
                )

            elif "timeout" in error_text.lower():
                friendly_error = (
                    "The LLM request took too long to respond. "
                    "Please try again."
                )

            else:
                friendly_error = (
                    "MAIChat encountered an unexpected backend error. "
                    "Please try again later."
                )

            yield friendly_error

            save_message(
                session_id=session_id,
                role="assistant",
                content=friendly_error
            )

    return StreamingResponse(
        response_generator(),
        media_type="text/plain"
    )