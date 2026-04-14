from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO, emit
from textblob import TextBlob
import requests
import json
import os

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

CHAT_FILE = "chat_history.json"

# ---------- LOAD ----------
def load_history():
    if os.path.exists(CHAT_FILE):
        try:
            with open(CHAT_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return []
    return []

# ---------- SAVE ----------
def save_history(history):
    with open(CHAT_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)

chat_history = load_history()

# ---------- EMOTION ----------
def get_text_emotion(text):
    polarity = TextBlob(text).sentiment.polarity
    if polarity > 0:
        return "happy"
    elif polarity < 0:
        return "sad"
    return "neutral"

# ---------- AI RESPONSE ----------
def get_ai_response(user_input, emotion):
    global chat_history

    chat_history.append({"role": "user", "content": user_input})

    try:
        response = requests.post(
            "http://127.0.0.1:11434/api/chat",
            json={
                "model": "llama3",
                "messages": [
                    {"role": "system", "content": f"User emotion: {emotion}. Reply short and friendly."},
                    *chat_history[-5:]
                ],
                "stream": False
            },
            timeout=120   # 🔥 FIXED (important)
        )

        data = response.json()
        print("DEBUG:", data)

        # 🔥 SAFE RESPONSE HANDLING
        reply = data.get("message", {}).get("content")

        if not reply:
            reply = data.get("response", "")

        if not reply:
            reply = "⚠️ Model not responding properly!"

    except Exception as e:
        print("ERROR:", e)
        reply = "⚠️ Ollama not running!"

    chat_history.append({"role": "assistant", "content": reply})
    save_history(chat_history)

    return reply

# ---------- ROUTES ----------
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/get_history')
def get_history():
    return jsonify(chat_history)

@app.route('/delete_chat', methods=['POST'])
def delete_chat():
    global chat_history
    chat_history = []
    save_history(chat_history)
    return jsonify({"status": "deleted"})

# ---------- SOCKET ----------
@socketio.on('send_message')
def handle_message(data):
    text = data.get('text', "")
    emotion = get_text_emotion(text)
    response = get_ai_response(text, emotion)

    emit('receive_message', {
        "response": response,
        "emotion": emotion
    })

# ---------- RUN ----------
if __name__ == "__main__":
    socketio.run(app, debug=True)