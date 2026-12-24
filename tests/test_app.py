"""Tests for the ChatBot Flask backend."""
from __future__ import annotations

import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as chatbot


class ChatBotTestCase(unittest.TestCase):
    def setUp(self):
        chatbot.app.config["TESTING"] = True
        self.client = chatbot.app.test_client()

    def test_health(self):
        r = self.client.get("/health")
        self.assertEqual(r.status_code, 200)
        data = r.get_json()
        self.assertEqual(data["status"], "ok")
        self.assertIn(data["mode"], ("openai", "offline"))

    def test_index_served(self):
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"<html", r.data.lower())

    def test_static_files_served(self):
        r = self.client.get("/style.css")
        self.assertEqual(r.status_code, 200)
        self.assertGreater(len(r.data), 100)

    def test_chat_requires_message(self):
        r = self.client.post("/chat", json={})
        self.assertEqual(r.status_code, 400)

    def test_chat_blank_message_rejected(self):
        r = self.client.post("/chat", json={"message": "   "})
        self.assertEqual(r.status_code, 400)

    def test_chat_offline_hello(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": ""}):
            r = self.client.post("/chat", json={"message": "hello"})
        self.assertEqual(r.status_code, 200)
        body = r.get_json()
        self.assertIn("response", body)
        self.assertTrue(body["response"].strip())

    def test_chat_sends_history(self):
        seen = {}

        class FakeClient:
            def __init__(self, **kw):
                self.chat = type("C", (), {"completions": self})()
            def create(self, **kw):
                seen.update(kw)
                msg = type("M", (), {"content": "fake reply"})()
                choice = type("Ch", (), {"message": msg})()
                return type("R", (), {"choices": [choice]})()

        with patch.dict(os.environ, {"OPENAI_API_KEY": "sk-test"}):
            with patch("openai.OpenAI", FakeClient):
                r = self.client.post("/chat", json={
                    "message": "what is gravity?",
                    "history": [
                        {"role": "user", "content": "hi"},
                        {"role": "assistant", "content": "hello"},
                    ],
                })
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["response"], "fake reply")
        roles = [m["role"] for m in seen["messages"]]
        self.assertEqual(roles[0], "system")
        self.assertIn("user", roles)
        self.assertEqual(seen["messages"][-1]["content"], "what is gravity?")

    def test_chat_falls_back_when_openai_errors(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": "sk-test"}):
            with patch("openai.OpenAI", side_effect=RuntimeError("boom")):
                r = self.client.post("/chat", json={"message": "hello"})
        self.assertEqual(r.status_code, 200)
        self.assertIn("response", r.get_json())

    def test_fallback_handles_many_messages(self):
        for msg in ("hi", "who are you?", "help", "tell me a joke", "bye", "random text"):
            reply = chatbot._fallback_reply(msg)
            self.assertTrue(reply and isinstance(reply, str))

    def test_fallback_time_and_date(self):
        self.assertIn("local time", chatbot._fallback_reply("what time is it"))
        self.assertIn("Today is", chatbot._fallback_reply("what date is it"))


if __name__ == "__main__":
    unittest.main()
