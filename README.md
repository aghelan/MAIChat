# MAIChat

MAIChat is a streaming LLM chat interface built for the Maistorage AI Engineer technical assessment. The system demonstrates a FastAPI backend, Gemini LLM integration, Streamlit frontend, SQLite-backed session memory, real-time streamed responses, clear conversation control, automated backend testing, and Docker-based deployment.

---

## 1. Project Objective

The objective of MAIChat is to build a simple LLM chat interface that can:

- Stream LLM responses token-by-token to the client side.
- Maintain simple chat session memory using a database.
- Allow the LLM to answer based on previous user messages in the same session.
- Provide a clean and user-friendly frontend interface.
- Support Docker-based deployment for consistent execution across environments.

---

## 2. Technology Stack

| Layer | Technology |
|---|---|
| Backend | FastAPI |
| Frontend | Streamlit |
| LLM Provider | Gemini API |
| Database | SQLite |
| Containerization | Docker, Docker Compose |
| Testing | pytest, FastAPI TestClient |
| Language | Python |

---

## 3. System Architecture

```text
User
  |
  v
Streamlit Frontend
  |
  v
FastAPI Backend
  |
  +----> Gemini API
  |
  +----> SQLite Database
```

The frontend sends user messages to the FastAPI backend.

The backend stores user messages in SQLite, retrieves previous chat history, constructs a context-aware prompt, sends it to Gemini, streams the response back to the frontend, and stores the assistant response in the database.

---

## 4. Key Features

### Streaming LLM Response

MAIChat uses FastAPI `StreamingResponse` to return the Gemini-generated response progressively to the frontend.

### Database-Backed Session Memory

Conversation history is stored in SQLite using a `session_id`.

For every new message, the backend retrieves previous messages for the same session and includes them in the LLM prompt.

### Clear Conversation Control

The frontend includes a Clear Conversation button.

This clears both:

- Streamlit frontend chat display
- SQLite backend session memory

### Error Handling

The backend handles common LLM provider errors, including:

- Gemini quota or rate-limit errors
- Invalid API key errors
- Timeout errors
- Unexpected backend errors

Instead of exposing raw provider errors, MAIChat returns user-friendly messages.

### Docker Deployment

The backend and frontend are containerized separately and orchestrated using Docker Compose.

---

## 5. Project Structure

```text
MAIChat/
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── llm_service.py
│   ├── schemas.py
│   ├── requirements.txt
│   ├── tests/
│   │   └── test_main.py
│   └── maichat.db
│
├── frontend/
│   ├── app.py
│   ├── requirements.txt
│   └── image.png
│
├── Dockerfile.backend
├── Dockerfile.frontend
├── docker-compose.yml
├── .dockerignore
├── .gitignore
├── .env.example
└── README.md
```

---

## 6. Environment Variables

Create a `.env` file inside the `backend` folder:

```env
GEMINI_API_KEY=your_gemini_api_key_here
LLM_MODEL=gemini-2.5-flash
DATABASE_URL=sqlite:///./maichat.db
```

Do not commit the `.env` file to GitHub or share it publicly.

---

## 7. Running Locally Without Docker

### 7.1 Start Backend

Open a terminal from the project root and run:

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Backend will run at:

```text
http://127.0.0.1:8000
```

Health check:

```text
http://127.0.0.1:8000/health
```

---

### 7.2 Start Frontend

Open another terminal from the project root and run:

```bash
cd frontend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Frontend will run at:

```text
http://localhost:8501
```

---

## 8. Running With Docker

Make sure Docker Desktop is running.

From the project root:

```bash
docker compose up --build
```

Frontend:

```text
http://localhost:8501
```

Backend:

```text
http://localhost:8000
```

Backend health check:

```text
http://localhost:8000/health
```

To stop the containers:

```bash
docker compose down
```

---

## 9. API Endpoints

### Health Check

```http
GET /health
```

Response:

```json
{
  "status": "ok",
  "message": "MAIChat backend is running"
}
```

---

### Stream Chat Response

```http
POST /chat/stream
```

Request body:

```json
{
  "session_id": "default-session",
  "message": "Hello, introduce yourself as MAIChat."
}
```

Response:

```text
Streamed assistant response
```

---

### Clear Chat History

```http
DELETE /chat/{session_id}
```

Example:

```http
DELETE /chat/default-session
```

Response:

```json
{
  "status": "success",
  "message": "Chat history cleared for session_id: default-session"
}
```

---

## 10. Testing

Backend tests are written using `pytest`.

Run tests from the backend folder:

```bash
cd backend
pytest
```

Current test coverage includes:

- Backend health endpoint test
- Empty message validation test
- Clear conversation endpoint test
- Chat streaming endpoint structure test

Expected result:

```text
4 passed
```

---

## 11. Testing Methodology

MAIChat was tested at multiple levels to verify functional correctness and system reliability.

### Backend Health Check Test

Purpose:

To verify that the FastAPI backend starts correctly and is reachable.

Test:

```text
GET /health
```

Expected result:

Returns HTTP 200 with backend running status.

---

### Request Validation Test

Purpose:

To ensure invalid user input is not processed.

Test:

```json
{
  "session_id": "default-session",
  "message": ""
}
```

Expected result:

The backend rejects the request because message content is empty.

---

### Streaming Response Test

Purpose:

To confirm that the backend streams the LLM response through `StreamingResponse`.

Test:

```json
{
  "session_id": "default-session",
  "message": "Introduce yourself as MAIChat."
}
```

Expected result:

The frontend receives and displays the assistant response progressively.

---

### Session Memory Test

Purpose:

To verify that the assistant can answer based on earlier messages in the same session.

Test flow:

```text
User: My name is Aghelan and I am preparing for a Maistorage AI Engineer interview.
User: What was my name?
User: What interview am I preparing for?
```

Expected result:

The assistant correctly remembers the user's name and interview context.

---

### Clear Conversation Test

Purpose:

To verify that the system can reset both frontend display and backend memory.

Test flow:

```text
1. Add conversation context.
2. Click Clear Conversation.
3. Ask about previous information.
```

Expected result:

The assistant no longer remembers the previous session context.

---

### External API Error Handling Test

Purpose:

To ensure the system handles Gemini API quota or rate-limit errors gracefully.

Expected result:

The frontend displays a clean user-friendly message instead of exposing raw provider error details.

---

## 12. Demo Flow

Recommended demo sequence:

1. Start the application using Docker Compose.
2. Open the Streamlit frontend.
3. Verify backend status is connected.
4. Ask:

```text
My name is Aghelan and I am preparing for a Maistorage AI Engineer interview.
```

5. Ask:

```text
What was my name?
```

6. Ask:

```text
What interview am I preparing for?
```

7. Click Clear Conversation.
8. Ask:

```text
What was my name?
```

The assistant should no longer remember the previous context.

---

## 13. Design Decisions

### Why FastAPI?

FastAPI was selected because it supports high-performance API development, request validation, clean endpoint structure, and streaming responses.

### Why Streamlit?

Streamlit was selected to build a simple and clean frontend quickly while still demonstrating frontend-to-backend integration.

### Why SQLite?

SQLite was selected because the task only requires simple session management for one chat session. It is lightweight, file-based, and easy to demonstrate.

### Why Gemini?

Gemini was selected as the LLM provider because it supports modern LLM application development and provides a cost-friendly option for prototyping.

### Why Docker?

Docker was used to provide a consistent deployment environment for both backend and frontend services.

---

## 14. Limitations

This project is a technical assessment prototype, so some production features are intentionally excluded:

- No user authentication
- No role-based access control
- No multi-user chat management
- No cloud deployment
- No PostgreSQL or Redis integration
- No advanced observability stack
- No mocked LLM provider in automated tests

---

## 15. Future Improvements

Possible future enhancements include:

- User authentication
- Multiple chat sessions
- PostgreSQL instead of SQLite
- Redis-based short-term memory cache
- React or Next.js frontend
- LLM provider abstraction for multiple models
- Mocked LLM tests to avoid consuming API quota
- RAG integration for enterprise document search
- Deployment to cloud or private infrastructure
- Logging and monitoring for production observability
- Rate limiting and request throttling

---

## 16. Summary

MAIChat demonstrates a complete lightweight LLM application with streaming response, FastAPI backend, Streamlit frontend, SQLite session memory, Gemini integration, testing, error handling, and Docker deployment.
