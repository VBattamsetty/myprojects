# 🏥 AI Medical Triage Bot

> Multi-agent LangGraph system that triages patient symptoms and routes them to the right specialist — deployable to **Google Cloud Run** via Docker + GitHub CI.

---

## 🧠 Architecture

```
User Symptoms
     │
     ▼
┌─────────────┐
│  Triage     │  ← Structured output (Pydantic) classifies severity
│  Agent      │    and picks the specialist
└──────┬──────┘
       │  Conditional routing (LangGraph)
  ┌────┴─────────────────────────┐
  │                              │
  ▼                              ▼
🩺 General Practitioner    ❤️  Cardiologist
🧠 Mental Health Specialist 🚨 Emergency Department
  │                              │
  └────────────┬─────────────────┘
               ▼
        ┌─────────────┐
        │ Synthesizer │  ← Adds header (severity badge, confidence %)
        │   Node      │    + medical disclaimer
        └─────────────┘
               │
               ▼
          Gradio Chat UI
```

### Concepts Used (from agentathon-code)
| Mission | Concept Applied |
|---------|----------------|
| `mission3-langgraph-workflow` | Conditional routing, StateGraph |
| `mission5-multiagents` | Supervisor-style agent routing |
| `mission4-reAct-tools` | Structured output with Pydantic |
| `small_business_bot` | Gradio + Cloud Run deployment pattern |

---

## 🚀 Run Locally

### Prerequisites
- Python 3.11+
- [uv](https://github.com/astral-sh/uv) installed
- An OpenAI API key

### Steps
```bash
cd medical_triage_bot

# Copy and fill in env
cp .env .env.local   # edit OPENAI_API_KEY

# Install dependencies
uv sync

# Run
uv run python app.py
```
Open http://localhost:8080

---

## 🐳 Deploy to Google Cloud Run

### 1. Build & push image
```bash
# Set your project
export PROJECT_ID=your-gcp-project-id
export REGION=us-central1
export IMAGE=gcr.io/$PROJECT_ID/medical-triage-bot

# Build
docker build -t $IMAGE .

# Push
docker push $IMAGE
```

### 2. Deploy to Cloud Run
```bash
gcloud run deploy medical-triage-bot \
  --image $IMAGE \
  --platform managed \
  --region $REGION \
  --allow-unauthenticated \
  --set-env-vars OPENAI_API_KEY=your-key-here \
  --port 8080
```

### Using GitHub + Cloud Build (recommended)
1. Push this folder to GitHub
2. Connect your repo to **Cloud Build**
3. Add a `cloudbuild.yaml` trigger on push to `main`
4. Cloud Build will automatically build the Docker image and deploy to Cloud Run

---

## 📋 Features

- ✅ **Multi-agent routing** — 4 specialist agents (GP, Cardiologist, Mental Health, Emergency)
- ✅ **Structured triage** — Pydantic model for reliable severity + specialist classification
- ✅ **Confidence score** — Shows how certain the triage agent is
- ✅ **Live routing path** — UI shows which agents were activated
- ✅ **Multi-turn chat** — Remembers conversation context
- ✅ **Medical disclaimer** — Always included in every response
- ✅ **Crisis helplines** — Indian mental health numbers always shown
- ✅ **Emergency escalation** — Dedicated emergency agent with first-aid instructions

---

## ⚠️ Disclaimer

This tool provides **general health information only** and is NOT a substitute for professional medical advice, diagnosis, or treatment. Always consult a qualified healthcare provider. In emergencies, call **112** (India).
