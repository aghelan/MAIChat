import os
import requests
import streamlit as st

# =========================
# MAIChat Frontend Settings
# =========================

BACKEND_BASE_URL = os.getenv("BACKEND_BASE_URL", "http://127.0.0.1:8000")
BACKEND_STREAM_URL = f"{BACKEND_BASE_URL}/chat/stream"
BACKEND_CLEAR_URL = f"{BACKEND_BASE_URL}/chat"
BACKEND_HEALTH_URL = f"{BACKEND_BASE_URL}/health"

SESSION_ID = "default-session"

# Logo path
LOGO_PATH = os.path.join(os.path.dirname(__file__), "image.png")


# =========================
# Page Configuration
# =========================

page_icon = LOGO_PATH if os.path.exists(LOGO_PATH) else "🤖"

st.set_page_config(
    page_title="MAIChat",
    page_icon=page_icon,
    layout="centered"
)


# =========================
# Custom Styling
# =========================

st.markdown(
    """
    <style>
        .main-title {
            font-size: 34px;
            font-weight: 800;
            margin-bottom: 0px;
            line-height: 1.1;
        }

        .subtitle {
            font-size: 15px;
            color: #8a8f98;
            margin-top: 4px;
            margin-bottom: 8px;
        }

        .header-container {
            margin-bottom: 28px;
        }

        .footer-note {
            font-size: 12px;
            color: #777777;
            text-align: center;
            margin-top: 20px;
        }

        .sidebar-caption {
            font-size: 13px;
            color: #9ca3af;
        }
    </style>
    """,
    unsafe_allow_html=True
)


# =========================
# Helper Functions
# =========================

def check_backend_status():
    try:
        response = requests.get(BACKEND_HEALTH_URL, timeout=5)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False


def clear_backend_conversation():
    try:
        response = requests.delete(f"{BACKEND_CLEAR_URL}/{SESSION_ID}", timeout=10)
        return response.status_code == 200, response.text
    except requests.exceptions.RequestException as error:
        return False, str(error)


# =========================
# Session State
# =========================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "conversation_cleared" not in st.session_state:
    st.session_state.conversation_cleared = False


# =========================
# Sidebar
# =========================

with st.sidebar:
    if os.path.exists(LOGO_PATH):
        st.image(LOGO_PATH, width=160)

    st.title("MAIChat")
    st.caption("Maistorage AI Engineer Technical Task")

    st.divider()

    backend_is_running = check_backend_status()

    st.subheader("System Status")

    if backend_is_running:
        st.success("Backend Connected")
    else:
        st.error("Backend Not Connected")
        st.warning("Start FastAPI backend first.")

    st.divider()

    st.subheader("Conversation Control")

    clear_clicked = st.button(
        "Clear Conversation",
        use_container_width=True,
        type="primary"
    )

    if clear_clicked:
        success, result = clear_backend_conversation()

        if success:
            st.session_state.messages = []
            st.session_state.conversation_cleared = True
            st.rerun()
        else:
            st.error("Failed to clear backend conversation memory.")
            st.caption(result)

    st.caption("Clears both the UI chat and SQLite session memory.")

    st.divider()

    st.subheader("System Components")
    st.caption("FastAPI Backend")
    st.caption("Gemini LLM Integration")
    st.caption("Streaming Response")
    st.caption("SQLite Session Memory")
    st.caption("Streamlit Frontend")


# =========================
# Main Header
# =========================

st.markdown('<div class="header-container">', unsafe_allow_html=True)

col1, col2 = st.columns([1, 6])

with col1:
    if os.path.exists(LOGO_PATH):
        st.image(LOGO_PATH, width=64)
    else:
        st.markdown("## 🤖")

with col2:
    st.markdown('<p class="main-title">MAIChat</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="subtitle">Streaming LLM Chat Interface with Database-Backed Session Memory</p>',
        unsafe_allow_html=True
    )

st.markdown('</div>', unsafe_allow_html=True)


if st.session_state.conversation_cleared:
    st.success("Conversation cleared successfully. A new chat session can now begin.")
    st.session_state.conversation_cleared = False


# =========================
# Display Chat History
# =========================

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# =========================
# Chat Input + Streaming
# =========================

user_input = st.chat_input("Ask MAIChat something...")

if user_input:
    if not check_backend_status():
        st.error("Backend is not running. Please start FastAPI first.")
        st.stop()

    user_input = user_input.strip()

    if not user_input:
        st.warning("Please enter a valid message.")
        st.stop()

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_input
        }
    )

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        assistant_response = ""

        try:
            payload = {
                "session_id": SESSION_ID,
                "message": user_input
            }

            with requests.post(
                BACKEND_STREAM_URL,
                json=payload,
                stream=True,
                timeout=120
            ) as response:

                if response.status_code != 200:
                    st.error(f"Backend error: {response.status_code}")
                    st.stop()

                for chunk in response.iter_content(
                    chunk_size=1024,
                    decode_unicode=True
                ):
                    if chunk:
                        assistant_response += chunk
                        response_placeholder.markdown(assistant_response)

        except requests.exceptions.ConnectionError:
            assistant_response = (
                "Unable to connect to MAIChat backend. "
                "Please make sure FastAPI is running on http://127.0.0.1:8000."
            )
            response_placeholder.error(assistant_response)

        except requests.exceptions.Timeout:
            assistant_response = "The request timed out. Please try again."
            response_placeholder.error(assistant_response)

        except Exception as error:
            assistant_response = f"Unexpected error: {str(error)}"
            response_placeholder.error(assistant_response)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": assistant_response
        }
    )


# =========================
# Footer
# =========================

st.markdown(
    '<p class="footer-note">MAIChat prototype built with FastAPI, Gemini, Streamlit, and SQLite.</p>',
    unsafe_allow_html=True
)