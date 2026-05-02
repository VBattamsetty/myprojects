import os
from typing import TypedDict, Annotated, List, Literal
from dotenv import load_dotenv

import gradio as gr
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, BaseMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field

load_dotenv()

# ══════════════════════════════════════════════════════
# STATE & STRUCTURED OUTPUT
# ══════════════════════════════════════════════════════

class MedicalState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    symptoms: str
    severity: str
    specialist: str
    triage_notes: str
    recommendation: str
    confidence: float
    routing_path: List[str]


class TriageDecision(BaseModel):
    severity: Literal["low", "medium", "high", "emergency"] = Field(
        description="Severity: low=mild, medium=moderate, high=serious, emergency=life-threatening"
    )
    specialist: Literal["general_practitioner", "cardiology", "mental_health", "emergency"] = Field(
        description="Best specialist for these symptoms"
    )
    triage_notes: str = Field(description="One-sentence clinical reasoning for this routing decision")
    confidence: float = Field(description="Confidence score 0.0–1.0", ge=0.0, le=1.0)


# ══════════════════════════════════════════════════════
# CONSTANTS
# ══════════════════════════════════════════════════════

SPECIALIST_INFO = {
    "general_practitioner": {"emoji": "🩺", "name": "General Practitioner"},
    "cardiology":           {"emoji": "❤️",  "name": "Cardiologist"},
    "mental_health":        {"emoji": "🧠",  "name": "Mental Health Specialist"},
    "emergency":            {"emoji": "🚨",  "name": "Emergency Department"},
}

SEVERITY_BADGE = {
    "low":       "🟢 LOW",
    "medium":    "🟡 MEDIUM",
    "high":      "🟠 HIGH",
    "emergency": "🔴 EMERGENCY",
}


def get_llm(temperature: float = 0.2) -> ChatOpenAI:
    return ChatOpenAI(model="gpt-4o-mini", temperature=temperature)


# ══════════════════════════════════════════════════════
# AGENT NODES
# ══════════════════════════════════════════════════════

def triage_node(state: MedicalState) -> dict:
    """Analyze symptoms and route to the right specialist."""
    llm = get_llm().with_structured_output(TriageDecision)

    symptoms = ""
    for msg in reversed(state["messages"]):
        if isinstance(msg, HumanMessage):
            symptoms = msg.content
            break

    decision = llm.invoke([
        SystemMessage(content="""You are a senior medical triage nurse. Analyze patient symptoms and decide:

ROUTING RULES:
- emergency         → chest pain + shortness of breath, stroke signs (FAST), unconsciousness, severe bleeding, overdose
- cardiology        → chest pain alone, palpitations, irregular heartbeat, hypertension, breathlessness at rest
- mental_health     → anxiety, depression, panic attacks, suicidal thoughts, insomnia, mood changes, stress
- general_practitioner → fever, cold, infections, headache, body aches, digestive issues, skin problems, general wellness

SEVERITY:
- emergency  → immediate danger to life
- high       → urgent, needs care today
- medium     → needs care within 1–2 days
- low        → mild, can manage at home"""),
        HumanMessage(content=f"Patient reports: {symptoms}"),
    ])

    return {
        "symptoms":     symptoms,
        "severity":     decision.severity,
        "specialist":   decision.specialist,
        "triage_notes": decision.triage_notes,
        "confidence":   decision.confidence,
        "routing_path": ["🔍 Triage Assessment"],
    }


def route_to_specialist(state: MedicalState) -> str:
    return state["specialist"]


def gp_node(state: MedicalState) -> dict:
    llm = get_llm(temperature=0.3)
    response = llm.invoke([
        SystemMessage(content="""You are a caring General Practitioner AI. Structure your response with:
1. **Likely Causes** – 2–3 probable explanations
2. **Immediate Steps** – rest, fluids, safe OTC medication if appropriate
3. **Warning Signs** – red flags that need urgent care
4. **Recommended Next Step** – home care, clinic visit, or ER?
5. **Home Remedies** – evidence-based comfort measures

Be warm, clear, and practical. Use markdown."""),
        HumanMessage(content=f"Symptoms: {state['symptoms']}\nTriage note: {state['triage_notes']}"),
    ])
    return {
        "recommendation": response.content,
        "routing_path": state.get("routing_path", []) + ["🩺 General Practitioner"],
    }


def cardiology_node(state: MedicalState) -> dict:
    llm = get_llm(temperature=0.1)
    response = llm.invoke([
        SystemMessage(content="""You are a Cardiology AI specialist. Respond with:
1. **⚠️ Urgency Check** – Is this potentially life-threatening right now?
2. **Cardiac Risk Factors** – relevant considerations
3. **Immediate Actions** – what to do RIGHT NOW
4. **Tests to Discuss with a Doctor** – ECG, blood work, etc.
5. **Lifestyle Advice** – relevant cardiac lifestyle factors
6. **Call 112 If** – be explicit about emergency criteria

Be thorough. Err on the side of caution for cardiac symptoms. Use markdown."""),
        HumanMessage(content=f"Symptoms: {state['symptoms']}\nTriage note: {state['triage_notes']}"),
    ])
    return {
        "recommendation": response.content,
        "routing_path": state.get("routing_path", []) + ["❤️ Cardiologist"],
    }


def mental_health_node(state: MedicalState) -> dict:
    llm = get_llm(temperature=0.4)
    response = llm.invoke([
        SystemMessage(content="""You are a compassionate Mental Health Specialist AI. Respond with:
1. **I Hear You** – acknowledge and validate their feelings
2. **What Might Be Happening** – gentle, non-diagnostic explanation
3. **Coping Strategies** – 2–3 evidence-based techniques (breathing, grounding, journaling)
4. **Professional Support** – types of professionals who can help
5. **Crisis Helplines (India)**:
   - iCall: 9152987821
   - Vandrevala Foundation: 1860-2662-345
   - iCharity: 1800-599-0019

Be warm, non-judgmental, and empathetic. Use gentle markdown."""),
        HumanMessage(content=f"Patient shares: {state['symptoms']}\nTriage note: {state['triage_notes']}"),
    ])
    return {
        "recommendation": response.content,
        "routing_path": state.get("routing_path", []) + ["🧠 Mental Health Specialist"],
    }


def emergency_node(state: MedicalState) -> dict:
    llm = get_llm(temperature=0.0)
    response = llm.invoke([
        SystemMessage(content="""You are an Emergency Medicine AI. This may be LIFE-THREATENING.

Start your response with: "🚨 CALL EMERGENCY SERVICES NOW — 112 (India) / 911 (US)"

Then provide:
1. **Call** – emergency numbers to dial
2. **While Waiting** – step-by-step first aid
3. **DO NOT** – critical things to avoid
4. **For Bystanders** – how others nearby can help
5. **Stay Calm** – brief reassurance

Be direct and concise. Every second counts."""),
        HumanMessage(content=f"EMERGENCY — Patient symptoms: {state['symptoms']}\nTriage note: {state['triage_notes']}"),
    ])
    return {
        "recommendation": response.content,
        "routing_path": state.get("routing_path", []) + ["🚨 Emergency Department"],
    }


def synthesizer_node(state: MedicalState) -> dict:
    """Wrap specialist response with triage header and disclaimer."""
    specialist = state.get("specialist", "general_practitioner")
    severity   = state.get("severity", "low")
    confidence = state.get("confidence", 0.0)
    notes      = state.get("triage_notes", "")

    info   = SPECIALIST_INFO.get(specialist, {"emoji": "🏥", "name": "Specialist"})
    badge  = SEVERITY_BADGE.get(severity, "🟢 LOW")

    header = (
        f"### {info['emoji']} Routed to: {info['name']}\n"
        f"**Severity:** {badge} &nbsp;|&nbsp; "
        f"**Confidence:** {confidence:.0%} &nbsp;|&nbsp; "
        f"**Triage Note:** *{notes}*\n\n---\n\n"
    )

    disclaimer = (
        "\n\n---\n"
        "> ⚠️ **Medical Disclaimer**: This AI provides general health information only. "
        "It is **NOT** a substitute for professional medical advice, diagnosis, or treatment. "
        "Always consult a qualified healthcare provider. "
        "**In emergencies, call 112 immediately.**"
    )

    final = header + state.get("recommendation", "") + disclaimer

    return {
        "messages":     [AIMessage(content=final)],
        "routing_path": state.get("routing_path", []) + ["✅ Response Ready"],
    }


# ══════════════════════════════════════════════════════
# BUILD LANGGRAPH
# ══════════════════════════════════════════════════════

def create_triage_agent():
    graph = StateGraph(MedicalState)

    graph.add_node("triage",                triage_node)
    graph.add_node("general_practitioner",  gp_node)
    graph.add_node("cardiology",            cardiology_node)
    graph.add_node("mental_health",         mental_health_node)
    graph.add_node("emergency",             emergency_node)
    graph.add_node("synthesizer",           synthesizer_node)

    graph.add_edge(START, "triage")
    graph.add_conditional_edges(
        "triage",
        route_to_specialist,
        {
            "general_practitioner": "general_practitioner",
            "cardiology":           "cardiology",
            "mental_health":        "mental_health",
            "emergency":            "emergency",
        },
    )
    for specialist in ["general_practitioner", "cardiology", "mental_health", "emergency"]:
        graph.add_edge(specialist, "synthesizer")

    graph.add_edge("synthesizer", END)

    return graph.compile()


agent = create_triage_agent()


# ══════════════════════════════════════════════════════
# CHAT HANDLER
# ══════════════════════════════════════════════════════

def respond(user_message: str, chat_history: list):
    if not user_message.strip():
        return "", chat_history, "Awaiting your symptoms…"

    chat_history.append({"role": "user", "content": user_message})

    lc_messages: List[BaseMessage] = []
    for msg in chat_history:
        if msg["role"] == "user":
            lc_messages.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            lc_messages.append(AIMessage(content=msg["content"]))

    initial_state: MedicalState = {
        "messages":       lc_messages,
        "symptoms":       "",
        "severity":       "low",
        "specialist":     "general_practitioner",
        "triage_notes":   "",
        "recommendation": "",
        "confidence":     0.0,
        "routing_path":   [],
    }

    try:
        result       = agent.invoke(initial_state)
        bot_msg      = result["messages"][-1].content
        routing_path = result.get("routing_path", [])
        routing_str  = "  →  ".join(routing_path)
        chat_history.append({"role": "assistant", "content": bot_msg})
        return "", chat_history, routing_str
    except Exception as e:
        err = f"⚠️ Error: {e}\n\nPlease ensure your `OPENAI_API_KEY` is set correctly."
        chat_history.append({"role": "assistant", "content": err})
        return "", chat_history, "Error during routing"


# ══════════════════════════════════════════════════════
# GRADIO UI
# ══════════════════════════════════════════════════════

CUSTOM_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

* { font-family: 'Inter', sans-serif; box-sizing: border-box; }

body, .gradio-container {
    background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%) !important;
    min-height: 100vh;
}

.main-header {
    text-align: center;
    padding: 2rem 1rem 1rem;
    background: linear-gradient(135deg, rgba(16,185,129,0.15), rgba(59,130,246,0.15));
    border-radius: 16px;
    border: 1px solid rgba(16,185,129,0.3);
    margin-bottom: 1rem;
}

.main-header h1 {
    font-size: 2.2rem;
    font-weight: 700;
    background: linear-gradient(90deg, #10b981, #3b82f6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0 0 0.4rem 0;
}

.main-header p {
    color: #94a3b8;
    font-size: 1rem;
    margin: 0;
}

.routing-box {
    background: rgba(15,23,42,0.8);
    border: 1px solid rgba(16,185,129,0.4);
    border-radius: 10px;
    padding: 0.75rem 1.2rem;
    color: #10b981;
    font-size: 0.85rem;
    font-weight: 500;
    letter-spacing: 0.02em;
}

.example-btn button {
    background: rgba(59,130,246,0.15) !important;
    border: 1px solid rgba(59,130,246,0.4) !important;
    color: #93c5fd !important;
    border-radius: 20px !important;
    font-size: 0.8rem !important;
    transition: all 0.2s ease !important;
}

.example-btn button:hover {
    background: rgba(59,130,246,0.3) !important;
    border-color: #3b82f6 !important;
    transform: translateY(-1px) !important;
}

.disclaimer-box {
    background: rgba(239,68,68,0.08);
    border: 1px solid rgba(239,68,68,0.3);
    border-radius: 10px;
    padding: 0.75rem 1.2rem;
    color: #fca5a5;
    font-size: 0.78rem;
    text-align: center;
    margin-top: 0.5rem;
}

footer { display: none !important; }
"""

EXAMPLE_SYMPTOMS = [
    "I have chest pain and shortness of breath",
    "I've been feeling very anxious and can't sleep",
    "Fever of 38.5°C for 3 days with body aches",
    "I feel heart palpitations and dizziness",
    "Feeling very low, no motivation, crying often",
    "Severe headache and vomiting suddenly",
]

with gr.Blocks(title="AI Medical Triage Assistant") as demo:

    gr.HTML("""
    <div class="main-header">
        <h1>🏥 AI Medical Triage System</h1>
        <p>Describe your symptoms → Our multi-agent system routes you to the right specialist instantly</p>
        <p style="font-size:0.8rem; margin-top:0.4rem; color:#64748b;">
            Powered by LangGraph · Multi-Agent Routing · GPT-4o-mini
        </p>
    </div>
    """)

    routing_display = gr.Textbox(
        label="🔀 Agent Routing Path",
        value="Awaiting your symptoms…",
        interactive=False,
        elem_classes=["routing-box"],
    )

    chatbot = gr.Chatbot(
        height=480,
        avatar_images=(None, "https://api.dicebear.com/7.x/bottts/svg?seed=medic"),
        show_label=False,
    )

    with gr.Row():
        msg_box = gr.Textbox(
            placeholder="Describe your symptoms in detail (e.g. chest pain, anxiety, fever…)",
            show_label=False,
            scale=8,
            container=False,
        )
        send_btn   = gr.Button("Send 🩺", variant="primary", scale=1)
        clear_btn  = gr.ClearButton([msg_box, chatbot], value="Clear", scale=1)

    gr.HTML("<p style='color:#64748b; font-size:0.8rem; margin:0.5rem 0 0.3rem;'>💡 Try an example:</p>")

    with gr.Row(elem_classes=["example-btn"]):
        for ex in EXAMPLE_SYMPTOMS:
            gr.Button(ex, size="sm").click(
                fn=lambda x=ex: x,
                outputs=msg_box,
            )

    gr.HTML("""
    <div class="disclaimer-box">
        ⚠️ <strong>Important:</strong> This tool provides general health information only and is NOT a substitute
        for professional medical advice. Always consult a qualified healthcare provider.
        In a medical emergency, call <strong>112</strong> immediately.
    </div>
    """)

    # Wire up interactions
    send_btn.click(respond, [msg_box, chatbot], [msg_box, chatbot, routing_display])
    msg_box.submit(respond, [msg_box, chatbot], [msg_box, chatbot, routing_display])


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8080))
    demo.launch(server_name="0.0.0.0", server_port=port, css=CUSTOM_CSS, theme=gr.themes.Base())
