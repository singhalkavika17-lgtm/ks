import os
from datetime import datetime
import streamlit as st
from dotenv import load_dotenv
from mistralai import Mistral

# Load API key
if os.path.exists(".env"):
    load_dotenv()
API_KEY = os.getenv("MISTRAL_API_KEY") or st.secrets.get("MISTRAL_API_KEY")

if not API_KEY:
    st.error("No MISTRAL_API_KEY found. Please set it in .env or Streamlit secrets.")
    st.stop()

# Initialize Mistral client
client = Mistral(api_key=API_KEY)

LOG_FILE = "chat_logs.txt"

def save_chat_log(user, bot):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        timestamp = datetime.now().strftime("[%Y-%m-%d %H:%M:%S]")
        f.write(f"{timestamp} USER: {user}\n")
        f.write(f"{timestamp} BOT: {bot}\n\n")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

st.title("Empathetic Chatbot (Mistral)")

user_message = st.text_input("Your Message")

if st.button("Send") and user_message.strip():
    messages = [{"role": "system", "content": "You are a calm empathetic listener.Do not be too empathetic or kind, act like a friend for the user. Keep responses short and ask one open-ended question."}]
    for user, bot in st.session_state.chat_history:
        messages.append({"role": "user", "content": user})
        messages.append({"role": "assistant", "content": bot})
    messages.append({"role": "user", "content": user_message})

    response = client.chat.complete(
        model="mistral-large-latest",
        messages=messages,
        temperature=0.7,
        max_tokens=300
    )

    reply = response.choices[0].message.content
    st.session_state.chat_history.append((user_message, reply))
    save_chat_log(user_message, reply)

for user, bot in st.session_state.chat_history:
    st.markdown(f"*You:* {user}")
    st.markdown(f"*Bot:* {bot}")
