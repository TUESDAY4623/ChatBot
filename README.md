# 🚀 Miracle Universe Chatbot

A modern, universe-inspired AI chatbot with a stunning frontend and powerful backend using OpenAI's ChatGPT API. Experience cosmic visuals like animated black hole vortex, aurora waves, and gravitational lensing chat bubbles!

---

## ✨ Features
- **Universe-inspired UI:** Animated black hole, aurora, cosmic particles, and portal borders
- **Modern glassmorphism & gradients**
- **Responsive, mobile-friendly design**
- **OpenAI ChatGPT-powered backend**
- **Super smooth chat experience with typing animation**

---

## 🛠️ Setup Instructions

### 1. Clone & Install
```bash
# Clone repo
cd chatbot
python -m venv venv
venv\Scripts\activate  # (Windows)
pip install -r requirements.txt
```

### 2. Set OpenAI API Key
```bash
# PowerShell (Windows)
$env:OPENAI_API_KEY="YOUR_OPENAI_KEY"
```
Or, edit `app.py` and directly paste your key (not recommended for production).

### 3. Run Backend
```bash
python app.py
```

### 4. Open the App
Open **http://localhost:5000** in your browser (the backend serves the frontend).

No API key? The bot still works in **offline mode** with a small built-in brain.

---

## 🖥️ File Structure
```
chatbot/
├── app.py           # Flask backend (OpenAI API)
├── requirements.txt # Python dependencies
├── index.html       # Frontend UI
├── style.css        # Frontend styles (universe theme)
├── script.js        # Frontend logic (chat, animation)
└── README.md        # This file
```

---

## 🪐 Customization
- **Change theme:** Edit `style.css` for colors, gradients, or effects
- **Change bot intelligence:** Edit `app.py` to use different OpenAI models or add your own logic
- **Add more cosmic effects:** Enhance `script.js` for more animations (planets, comets, etc)

---

## 📸 Preview
![screenshot](https://user-images.githubusercontent.com/placeholder/universe-chatbot-demo.png)

---

## 🙏 Credits
- [OpenAI](https://openai.com/) for the API
- [Google Fonts](https://fonts.google.com/)
- Inspiration: The wonders and miracles of the universe!

---

## 💫 License
MIT 