from flask import Flask, render_template, request, jsonify
from textblob import TextBlob
from datetime import datetime
import sqlite3
import requests

app = Flask(__name__)

# 🔑 Groq API Key
API_KEY = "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"

DB = 'chatbot.db'


def init_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS chats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_message TEXT,
        bot_reply TEXT,
        mood TEXT,
        created_at TEXT
    )''')
    conn.commit()
    conn.close()


def detect_mood(text):
    polarity = TextBlob(text).sentiment.polarity
    if polarity < -0.3:
        return 'sad'
    elif polarity > 0.3:
        return 'happy'
    return 'neutral'


def generate_reply(msg, mood):
    try:
        url = "https://api.groq.com/openai/v1/chat/completions"

        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": [
                {
                    "role": "system",
                    "content": "You are a supportive mental health chatbot. Respond in a friendly, human-like, helpful way."
                },
                {
                    "role": "user",
                    "content": f"User mood: {mood}\nUser message: {msg}"
                }
            ],
            "max_tokens": 500
        }

        response = requests.post(url, json=payload, headers=headers)
        data = response.json()

        if "choices" in data:
            return data["choices"][0]["message"]["content"]
        else:
            return f"API Error: {data}"

    except Exception as e:
        return f"Error: {str(e)}"


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    user_message = data.get('message', '')

    mood = detect_mood(user_message)
    reply = generate_reply(user_message, mood)

    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute(
        'INSERT INTO chats (user_message, bot_reply, mood, created_at) VALUES (?, ?, ?, ?)',
        (user_message, reply, mood, datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    )
    conn.commit()
    conn.close()

    return jsonify({'reply': reply, 'mood': mood})


if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5001)