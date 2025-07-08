from flask import Flask, request, jsonify
from flask_cors import CORS
import openai
import os

app = Flask(__name__)
CORS(app)

# Yahan apna OpenAI API key daal (ya env variable se le)
openai.api_key = os.getenv("OPENAI_API_KEY", "YAHAN_APNA_API_KEY_DAAL")

@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message")
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",  # ya "gpt-4" agar access hai
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": user_message}
            ]
        )
        bot_reply = response.choices[0].message.content.strip()
    except Exception as e:
        bot_reply = "Sorry, kuch error aa gaya: " + str(e)
    return jsonify({"response": bot_reply})

if __name__ == "__main__":
    app.run(debug=True) 