# 🩺 Dear Doctor AI

**Dear Doctor AI** is a sophisticated, multi-agent medical diagnostic and prescription assistant built with LangGraph, Python, and Gradio. It leverages advanced Large Language Models (LLMs) and real-time internet search to diagnose symptoms, find generic alternatives, and ensure patient safety through a Human-in-the-Loop (HITL) architecture.

## 🌟 Key Features

- **Multi-Agent Diagnostics:** Uses LLMs to analyze patient symptoms, suggest potential diagnoses, and propose treatment plans.
- **Real-Time Web Research:** Integrates the Serper API to actively search the internet for exact drug formulas, active ingredients, and cheaper generic alternatives.
- **Human-in-the-Loop (HITL) Safety Check:** If the AI suggests a medication that requires a prescription, has strong side effects, or is otherwise dangerous (e.g., antibiotics, steroids, narcotics), the system automatically **pauses execution**. It prompts the user via the UI to confirm they hold a valid physical prescription before proceeding.
- **Structured Outputs:** Uses Pydantic to ensure the LLM returns consistent, structured medical data.
- **Markdown Prescription Pad:** Generates a clean, professional, and formatted final prescription including disclaimers, dosages, dietary advice, and follow-up questions.

## 🛠️ Technology Stack

- **Core Logic:** Python 3.11+
- **Agent Orchestration:** LangGraph & LangChain (`StateGraph`, `MemorySaver`)
- **LLM Provider:** OpenRouter (Configured for `qwen/qwen-plus`, but compatible with OpenAI/Google via environment variables)
- **Search Tool:** Serper API
- **User Interface:** Gradio 6
- **Package Management:** `uv`
- **Deployment:** Docker & Google Cloud Run

## 🚀 Getting Started Locally

### Prerequisites
- Python 3.11+
- Install `uv`: `pip install uv`

### 1. Environment Variables
Copy `.env.example` to `.env` (or create a new `.env` file) and add your keys. Do not commit this file!
```env
GOOGLE_API_KEY=your_google_key
SERPER_API_KEY=your_serper_key
DASHSCOPE_API_KEY=your_openrouter_or_dashscope_key
PORT=8080
```

### 2. Install Dependencies
Using `uv`, installation is lightning fast:
```bash
uv sync
```

### 3. Run the Application
```bash
uv run python app.py
```
Open your browser and navigate to `http://localhost:8080`.

## ☁️ Deployment (Google Cloud Run)

This repository is pre-configured with a `Dockerfile` optimized for Cloud Run deployments.

1. **Clone the repository inside Google Cloud Shell:**
   ```bash
   git clone https://github.com/VBattamsetty/myprojects.git
   cd myprojects
   git checkout dear-doctor
   ```

2. **Deploy directly from source:**
   ```bash
   gcloud run deploy dear-doctor-bot \
     --source . \
     --region us-central1 \
     --allow-unauthenticated \
     --port 8080
   ```

3. **Set your Secrets:**
   Go to the Google Cloud Console ➔ Cloud Run ➔ dear-doctor-bot ➔ Edit & Deploy New Revision ➔ Variables & Secrets. 
   Add your `GOOGLE_API_KEY`, `SERPER_API_KEY`, and `DASHSCOPE_API_KEY`, then deploy the new revision.

---
*Disclaimer: ⚠️ This AI is for educational and demonstrative purposes only and is NOT a substitute for a licensed physical doctor.*
