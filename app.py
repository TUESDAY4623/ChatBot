"""Miracle Universe Chatbot — Flask backend.

Uses the OpenAI API when OPENAI_API_KEY is set (v1+ SDK); otherwise falls
back to a small built-in rule-based brain so the app works offline.
"""
from __future__ import annotations

import os
import random
import sys
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
MAX_HISTORY = 12

app = Flask(__name__, static_folder=None)
CORS(app)

_FALLBACK_RULES = [
    (("hi", "hello", "hey", "namaste", "hola", "yo "), [
        "Hello, traveller! Ask me anything about the universe.",
        "Hey there! How can I help you today?",
    ]),
    (("who are you", "your name", "what are you"), [
        "I'm the Miracle Universe Chatbot — your cosmic companion.",
    ]),
    (("help", "what can you do"), [
        "I can answer questions, brainstorm ideas, or just chat. With an OpenAI key I become a full LLM; offline I answer common things.",
    ]),
    (("time",), ["__TIME__"]),
    (("date", "today"), ["__DATE__"]),
    (("bye", "goodbye", "see you"), ["Goodbye! Fly safe among the stars. ✨"]),
    (("joke",), [
        "Why did the star go to school? To get a little brighter!",
        "Why do astronauts love the moon? Because it's out of this world!",
    ]),
]


def _fallback_reply(message: str) -> str:
    from datetime import datetime
    text = message.lower().strip()
    for triggers, replies in _FALLBACK_RULES:
        if any(t in text for t in triggers):
            reply = random.choice(replies)
            if reply == "__TIME__":
                return f"The local time is {datetime.now().strftime('%H:%M:%S')}."
            if reply == "__DATE__":
                return f"Today is {datetime.now().strftime('%A, %d %B %Y')}."
            return reply
    if text.endswith("?"):
        return ("Good question! Offline mode can't reason deeply — set OPENAI_API_KEY "
                "for full AI answers. Meanwhile, my best guess: it depends — tell me more.")
    return (f"I heard you say: \"{message.strip()[:200]}\". "
            "I'm running in offline mode; add an OpenAI key for richer answers.")


def _openai_reply(message: str, history: list[dict]) -> str | None:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return None
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        messages = [{"role": "system", "content": "You are a helpful, friendly assistant."}]
        for h in history[-MAX_HISTORY:]:
            if h.get("role") in ("user", "assistant") and h.get("content"):
                messages.append({"role": h["role"], "content": h["content"]})
        messages.append({"role": "user", "content": message})
        response = client.chat.completions.create(
            model=MODEL, messages=messages, temperature=0.7, timeout=30,
        )
        reply = (response.choices[0].message.content or "").strip()
        return reply or None
    except Exception as exc:  # API error, bad key, network failure...
        app.logger.warning("OpenAI call failed, using fallback: %s", exc)
        return None


@app.get("/")
def index():
    return send_from_directory(BASE_DIR, "index.html")


@app.get("/<path:filename>")
def static_files(filename: str):
    if filename.startswith("api/") or filename == "chat":
        return jsonify({"error": "not found"}), 404
    return send_from_directory(BASE_DIR, filename)


@app.get("/health")
def health():
    return jsonify({
        "status": "ok",
        "mode": "openai" if os.getenv("OPENAI_API_KEY", "").strip() else "offline",
        "model": MODEL,
    })


@app.post("/chat")
def chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify({"error": "message is required"}), 400
    history = data.get("history") or []
    if not isinstance(history, list):
        history = []
    reply = _openai_reply(message, history)
    if reply is None:
        reply = _fallback_reply(message)
    return jsonify({"response": reply})


if __name__ == "__main__":
    host = os.getenv("CHATBOT_HOST", "127.0.0.1")
    port = int(os.getenv("CHATBOT_PORT", "5000"))
    app.run(host=host, port=port, debug=os.getenv("CHATBOT_DEBUG") == "1")
