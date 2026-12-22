
import os
import time
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

# ============================================================
# 1. LOAD ENVIRONMENT VARIABLES
# ============================================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

# ============================================================
# 2. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Mitra AI",
    page_icon="🤖",
    layout="centered",
)

# ============================================================
# 3. API KEY CHECK
# ============================================================

if not api_key:
    st.error("GEMINI_API_KEY is not configured.")
    st.info("Please add your Gemini API key to the .env file.")
    st.stop()

# ============================================================
# 4. GEMINI CLIENT WITH RETRY
# ============================================================

retry_options = types.HttpRetryOptions(
    attempts=5,
    initial_delay=2.0,
    max_delay=30.0,
    http_status_codes=[408, 429, 500, 502, 503, 504],
)

client = genai.Client(
    api_key=api_key,
    http_options=types.HttpOptions(
        retry_options=retry_options,
    ),
)

MODEL_NAME = "gemini-3.6-flash"

# ============================================================
# 5. CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(
            180deg,
            #1a2639 0%,
            #172338 55%,
            #111925 100%
        );
        color: white;
    }

    .block-container {
        max-width: 760px;
        padding-top: 30px;
        padding-bottom: 130px;
    }

    .mitra-title {
        text-align: center;
        font-size: 38px;
        font-weight: 700;
        color: #f1f5f9;
        margin-bottom: 25px;
    }

    .created-text {
        text-align: center;
        font-size: 15px;
        color: #d5dce7;
        margin-bottom: 15px;
    }

    .creator-name {
        text-align: center;
        font-size: 40px;
        font-weight: 700;
        color: #dce4ef;
        margin-bottom: 40px;
    }

    .student-text {
        text-align: center;
        font-size: 25px;
        font-weight: 600;
        color: #dce4ef;
        margin-bottom: 40px;
    }

    [data-testid="stChatMessage"] {
        border-radius: 12px;
        padding: 10px 12px;
        margin-bottom: 14px;
    }

    [data-testid="stChatMessage"]:has(
        [data-testid="chatAvatarIcon-user"]
    ) {
        background: #202733;
    }

    [data-testid="stChatMessage"]:has(
        [data-testid="chatAvatarIcon-assistant"]
    ) {
        background: transparent;
    }

    [data-testid="stChatMessage"] p {
        color: #f1f5f9;
        font-size: 15px;
        line-height: 1.6;
    }

    [data-testid="stChatInput"] {
        background: #0d1017;
        padding-top: 15px;
        padding-bottom: 25px;
    }

    [data-testid="stChatInput"] > div {
        background: #272831;
        border: 1px solid #ff3943;
        border-radius: 8px;
        box-shadow: none;
    }

    [data-testid="stChatInput"] textarea {
        background: transparent !important;
        color: white !important;
        font-size: 14px !important;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: #a7a9b3 !important;
        opacity: 1;
    }

    [data-testid="stChatInput"] > div:focus-within {
        border-color: #ff3943;
        box-shadow: 0 0 0 1px #ff3943;
    }

    [data-testid="stChatInput"] button {
        background: #454752 !important;
        border-radius: 8px;
    }

    [data-testid="stChatInput"] button:hover {
        background: #5a5c68 !important;
    }

    ::-webkit-scrollbar {
        width: 7px;
    }

    ::-webkit-scrollbar-track {
        background: #111722;
    }

    ::-webkit-scrollbar-thumb {
        background: #394355;
        border-radius: 10px;
    }

    @media (max-width: 600px) {
        .block-container {
            padding-left: 15px;
            padding-right: 15px;
            padding-top: 20px;
        }

        .mitra-title {
            font-size: 30px;
        }

        .creator-name {
            font-size: 32px;
            margin-bottom: 30px;
        }

        .student-text {
            font-size: 20px;
            margin-bottom: 30px;
        }

        [data-testid="stChatMessage"] {
            padding: 8px;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# 6. HEADER
# ============================================================

st.markdown(
    """
    <div class="mitra-title">
        🤖 Mitra AI
    </div>

    <div class="created-text">
        Created by
    </div>

    <div class="creator-name">
        Mujthaba
    </div>

    <div class="student-text">
        Data Science Student, GTEC Kuthuparamba
    </div>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# 7. CHAT HISTORY
# ============================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

# ============================================================
# 8. DISPLAY OLD MESSAGES
# ============================================================

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ============================================================
# 9. CHAT INPUT
# ============================================================

user_input = st.chat_input(
    "Ask Mitra AI something..."
)

# ============================================================
# 10. HANDLE USER MESSAGE
# ============================================================

if user_input:

    # Save user message
    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_input,
        }
    )

    # Display user message
    with st.chat_message("user"):
        st.markdown(user_input)

    # Prepare conversation history
    conversation = []

    for message in st.session_state.messages:
        role = "user" if message["role"] == "user" else "model"

        conversation.append(
            {
                "role": role,
                "parts": [
                    {
                        "text": message["content"],
                    }
                ],
            }
        )

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner("Mitra AI is thinking..."):

            try:
                response = client.models.generate_content(
                    model=MODEL_NAME,
                    contents=conversation,
                    config=types.GenerateContentConfig(
                        system_instruction=(
                            "You are Mitra AI, a helpful and friendly AI assistant. "
                            "Answer clearly and accurately. "
                            "You can understand Malayalam and English. "
                            "If the user asks in Malayalam, reply in Malayalam. "
                            "Explain technical topics in simple language."
                        ),
                    ),
                )

                reply = response.text

                if not reply:
                    reply = "No response received. Please try again."

                st.markdown(reply)

            except Exception as e:

                error_message = str(e)

                if "503" in error_message:
                    reply = (
                        "Mitra AI server is temporarily busy. "
                        "Please wait a little and try again."
                    )

                elif "429" in error_message:
                    reply = (
                        "API rate limit reached. "
                        "Please wait before sending another message."
                    )

                elif "API_KEY_INVALID" in error_message:
                    reply = (
                        "Invalid Gemini API key. "
                        "Please check your .env file."
                    )

                else:
                    reply = f"An error occurred: {error_message}"

                st.error(reply)

    # Save assistant response
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": reply,
        }
    )
