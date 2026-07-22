# ⚡ QuantAI - AI Prompt Limit Tracker & Analytics

A full-stack, real-time web application designed to track, manage, and analyze prompt limits across multiple AI platforms (ChatGPT, Claude, Gemini, Copilot, DeepSeek, Perplexity, etc.).

![QuantAI Banner](https://img.shields.io/badge/Python-3.12-blue.svg) ![Flask](https://img.shields.io/badge/Flask-3.0.3-green.svg) ![SQLite](https://img.shields.io/badge/SQLite-3-blue.svg) ![License](https://img.shields.io/badge/License-MIT-orange.svg)

---

## ✨ Features

* 🔐 **Secure User Authentication**: Full Signup & Login system with password hashing (`werkzeug.security`) and session management.
* 💻 **Glassmorphic Dark Dashboard**: Modern UI with real-time prompt counters and glowing status indicators (Safe, Warning, Danger).
* ⏱️ **Behavior B Live Countdown Timers**: Rolling window timers that remain idle when prompt usage is `0`, and start counting down live (`Resets in: 02h 59m 59s`) upon sending your first prompt.
* ➕ **Custom AI Tracker Support**: Add or remove custom AI models (e.g. DeepSeek, Perplexity, Mistral, Llama) with custom prompt limits and reset windows.
* 📜 **Comprehensive Audit Logs**: Complete chronological history of every prompt increment, decrement, and reset with action badges.
* 📊 **Chart.js Visual Analytics**: Interactive Bar and Doughnut charts visualizing prompt distribution fed by dynamic REST API endpoints (`/api/analytics`).

---

## 🛠️ Tech Stack

* **Backend**: Python 3.12, Flask 3.0.3, SQLite3 (Foreign Keys enabled, Row Factory)
* **Frontend**: HTML5, Vanilla CSS3 (Glassmorphism), JavaScript ES6+
* **Data Visualization**: Chart.js 4.x
* **Security**: Scrypt / PBKDF2 Password Hashing, Session Cookies

---

## 🚀 How to Run QuantAI on Your PC

Follow these simple steps to run QuantAI locally on any computer (Windows, Mac, or Linux):

### 1. Prerequisites
Make sure you have **Python 3.x** and **Git** installed on your system.

### 2. Clone the Repository
Open your Terminal or Command Prompt and run:
```bash
git clone https://github.com/rishi29t/Quant-Ai.git
cd Quant-Ai
```

### 3. Install Dependencies
Install the required Python packages:
```bash
pip install -r requirements.txt
```

### 4. Run the Application
Start the Flask development server:
```bash
python app.py
```

### 5. Open in Your Browser
Open your browser and navigate to:
👉 **`http://127.0.0.1:5000`**

Create an account, set your prompt limits, and start tracking!

---

## 📜 License
This project is open-source and available under the [MIT License](LICENSE).
