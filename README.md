# JARVIS — SecuTrack Business Assistant

JARVIS is a voice-enabled business assistant prototype built for SecuTrack.

It combines browser-based voice recording, FastAPI, Whisper, Ollama, and a tool-based business data system to provide a natural interface for accessing business information.

## 🚀 Current Features

- 🎤 Browser microphone recording
- 🗣️ Speech-to-text using Whisper
- 🧠 Local LLM using Ollama
- 🔧 Tool-based business actions
- 📊 Sales data retrieval
- 📈 Sales comparison
- ⚡ FastAPI backend
- 🌐 HTML/CSS/JavaScript frontend
- 🔊 Experimental text-to-speech support

## 🏗️ Architecture

```text
                ┌─────────────────┐
                │   JARVIS UI     │
                │ HTML/CSS/JS     │
                └────────┬────────┘
                         │
                         ▼
                ┌─────────────────┐
                │     FastAPI     │
                │      API        │
                └────────┬────────┘
                         │
             ┌───────────┴───────────┐
             │                       │
             ▼                       ▼
      ┌─────────────┐        ┌─────────────┐
      │   Whisper   │        │   Ollama    │
      │ Speech →    │        │ Local LLM   │
      │    Text     │        │             │
      └──────┬──────┘        └──────┬──────┘
             │                      │
             └──────────┬───────────┘
                        ▼
                 ┌─────────────┐
                 │ Tool System │
                 └──────┬──────┘
                        ▼
                 ┌─────────────┐
                 │ Business    │
                 │    Data     │
                 └─────────────┘
Jarvis-Secutrack/
│
├── backend/
│   ├── executor.py
│   ├── jarvis.py
│   ├── llm.py
│   ├── microphone.py
│   ├── speech.py
│   ├── tool_registry.py
│   ├── tools.py
│   └── tts.py
│
├── frontend/
│   ├── app.js
│   ├── index.html
│   └── style.css
│
├── mock_api/
│   ├── api.py
│   ├── data.py
│   └── service.py
│
├── .gitignore
└── README.md
🛠️ Tech Stack
Python
FastAPI
Uvicorn
Whisper
Ollama
Llama 3.2 3B
JavaScript
HTML
CSS
SoundDevice
Pydantic
⚙️ Setup
1. Clone the repository
git clone https://github.com/rohan099rx/Jarvis-Secutrack.git
cd Jarvis-Secutrack
2. Create virtual environment
python3 -m venv venv
source venv/bin/activate
3. Install dependencies
pip install fastapi uvicorn python-multipart ollama openai-whisper sounddevice scipy
4. Install Ollama

Install Ollama and pull the model:

ollama pull llama3.2:3b
▶️ Run Backend

From the project root:

source venv/bin/activate
python -m uvicorn mock_api.api:app --reload

Backend:

http://127.0.0.1:8000

FastAPI documentation:

http://127.0.0.1:8000/docs
🌐 Run Frontend

Open another terminal:

cd frontend
python -m http.server 5500

Then open:

http://localhost:5500

Allow microphone access when the browser asks for permission.

🔌 API
Health Check
GET /
JARVIS Chat
POST /jarvis

Example:

{
  "message": "Give me this month's sales"
}

Response:

{
  "response": "This month's sales are as follows..."
}
Sales
GET /sales?period=this_month

Example:

{
  "period": "this_month",
  "total_sales": 125,
  "total_value": 450000
}
💡 Example

User:

Give me this month's sales.

JARVIS:

This month's sales are as follows:


Total sales: 125
Total value: $450,000

User:

Compare this month with last month.

JARVIS:

Current month: $450,000
Previous month: $600,000
Difference: -$150,000
Percentage change: -25%
