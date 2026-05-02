import os
import json
import requests
from typing import TypedDict, Annotated, List, Literal, Optional
from dotenv import load_dotenv

import gradio as gr
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, BaseMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver
from pydantic import BaseModel, Field

load_dotenv()

# ══════════════════════════════════════════════════════
# STATE & STRUCTURED OUTPUT
# ══════════════════════════════════════════════════════

class DoctorState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    diagnosis: str
    proposed_drugs: List[str]
    is_dangerous: bool
    research_results: str
    human_prescription_confirmation: Optional[str]
    final_prescription: str

class DiagnosisDecision(BaseModel):
    diagnosis: str = Field(description="Brief medical diagnosis based on symptoms")
    proposed_drugs: List[str] = Field(description="List of proposed drug names (e.g., ['Amoxicillin', 'Paracetamol'])")
    is_dangerous: bool = Field(description="True if ANY proposed drug is a prescription-only antibiotic, steroid, narcotic, or has severe side effects. False for basic OTC like Paracetamol.")

# ══════════════════════════════════════════════════════
# UTILS & TOOLS
# ══════════════════════════════════════════════════════

def get_llm(temperature: float = 0.2) -> ChatOpenAI:
    api_key = os.getenv("DASHSCOPE_API_KEY")
    return ChatOpenAI(
        model="qwen/qwen-plus", 
        temperature=temperature,
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1"
    )

def serper_search(query: str) -> str:
    """Search the web for drug formulas and generic alternatives."""
    api_key = os.getenv("SERPER_API_KEY")
    if not api_key:
        return "Serper API key missing. Could not perform search."
    
    url = "https://google.serper.dev/search"
    payload = json.dumps({"q": query})
    headers = {
        'X-API-KEY': api_key,
        'Content-Type': 'application/json'
    }
    try:
        response = requests.post(url, headers=headers, data=payload, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        snippets = []
        if 'answerBox' in data and 'snippet' in data['answerBox']:
            snippets.append(f"Answer Box: {data['answerBox']['snippet']}")
            
        for idx, result in enumerate(data.get("organic", [])[:3]):
            snippets.append(f"Result {idx+1}: {result.get('snippet', '')}")
            
        return "\n".join(snippets) if snippets else "No useful information found."
    except Exception as e:
        return f"Search failed: {str(e)}"

# ══════════════════════════════════════════════════════
# AGENT NODES
# ══════════════════════════════════════════════════════

def diagnose_node(state: DoctorState) -> dict:
    """Diagnose the problem and propose drugs."""
    llm = get_llm().with_structured_output(DiagnosisDecision)
    
    symptoms = "\n".join([m.content for m in state["messages"] if isinstance(m, HumanMessage)])
    
    sys_prompt = """You are Dear Doctor, an AI acting as a medical diagnostic engine.
    Analyze the user's symptoms and determine the likely diagnosis.
    Suggest specific drugs for treatment.
    CRITICAL: You must mark `is_dangerous` as TRUE if ANY suggested drug requires a doctor's prescription (like antibiotics, strong painkillers, steroids, psychiatric meds, etc.).
    Mark `is_dangerous` as FALSE ONLY for mild Over-The-Counter (OTC) drugs like Paracetamol, mild antacids, vitamins, etc."""
    
    decision = llm.invoke([
        SystemMessage(content=sys_prompt),
        HumanMessage(content=f"Patient symptoms: {symptoms}")
    ])
    
    # Also add the diagnosis to messages so the user can see it being processed
    diag_msg = AIMessage(content=f"🧠 **Diagnosis Analysis:**\nI suspect this is {decision.diagnosis}.\nProposed treatment includes: {', '.join(decision.proposed_drugs)}.")
    
    return {
        "diagnosis": decision.diagnosis,
        "proposed_drugs": decision.proposed_drugs,
        "is_dangerous": decision.is_dangerous,
        "messages": [diag_msg]
    }

def research_node(state: DoctorState) -> dict:
    """Research the proposed drugs for formulas and generic alternatives."""
    drugs = state.get("proposed_drugs", [])
    if not drugs:
         return {"research_results": "No drugs proposed."}
         
    query = f"Generic alternatives and active formula for {' and '.join(drugs)}"
    results = serper_search(query)
    
    res_msg = AIMessage(content=f"🔍 **Researching alternatives:**\nFound active ingredients and generic equivalents for the suggested medications.")
    
    return {
        "research_results": results,
        "messages": [res_msg]
    }

def hitl_router(state: DoctorState) -> str:
    """Route to human_review if dangerous, else proceed to prescribe."""
    if state.get("is_dangerous", False):
        return "human_review_node"
    return "prescribe_node"

def human_review_node(state: DoctorState) -> dict:
    """Explicit Human In The Loop node. The graph will interrupt BEFORE this node."""
    # When execution resumes, it hits this node. The user's feedback is already in state.
    feedback = state.get("human_prescription_confirmation", "").strip().lower()
    
    if feedback in ["yes", "y", "yeah", "i do", "i have"]:
        return {"messages": [AIMessage(content="✅ Prescription confirmed. Proceeding with details.")]}
    else:
        return {"messages": [AIMessage(content="🚫 You indicated you do NOT have a prescription. I cannot safely prescribe this medication. Please consult a physical doctor immediately.")]}

def prescribe_node(state: DoctorState) -> dict:
    """Generate the final prescription."""
    
    # If it was dangerous and the user said no, abort prescribing the dangerous drug.
    if state.get("is_dangerous", False):
        feedback = state.get("human_prescription_confirmation", "").strip().lower()
        if feedback not in ["yes", "y", "yeah", "i do", "i have"]:
            return {"final_prescription": "Prescription aborted due to lack of valid physical prescription."}

    llm = get_llm(temperature=0.3)
    sys_prompt = """You are Dear Doctor. Write a clear, professional medical prescription.
    
    Format requirements:
    1. Start with an explicit disclaimer: "⚠️ **AI SUGGESTION ONLY - NOT A SUBSTITUTE FOR A PHYSICAL DOCTOR**"
    2. **Diagnosis**: Brief summary.
    3. **Medicines**: List names (including generic alternatives found in research), Dosage, Duration, and When to take (e.g., After meals).
    4. **Diet & Lifestyle Advice**: Relevant to the diagnosis.
    5. **Follow-up**: Always end with: "Would you like more details about these medications or side effects?"
    
    Make it look like a neat markdown prescription pad."""
    
    context = f"""
    Diagnosis: {state['diagnosis']}
    Proposed Drugs: {state['proposed_drugs']}
    Research (Generics/Formulas): {state['research_results']}
    """
    
    response = llm.invoke([
        SystemMessage(content=sys_prompt),
        HumanMessage(content=context)
    ])
    
    return {
        "final_prescription": response.content,
        "messages": [AIMessage(content=response.content)]
    }

# ══════════════════════════════════════════════════════
# BUILD LANGGRAPH
# ══════════════════════════════════════════════════════

def create_doctor_agent():
    graph = StateGraph(DoctorState)
    
    graph.add_node("diagnose", diagnose_node)
    graph.add_node("research", research_node)
    graph.add_node("human_review_node", human_review_node)
    graph.add_node("prescribe_node", prescribe_node)
    
    graph.add_edge(START, "diagnose")
    graph.add_edge("diagnose", "research")
    
    graph.add_conditional_edges(
        "research",
        hitl_router,
        {
            "human_review_node": "human_review_node",
            "prescribe_node": "prescribe_node"
        }
    )
    
    graph.add_edge("human_review_node", "prescribe_node")
    graph.add_edge("prescribe_node", END)
    
    memory = MemorySaver()
    # Interrupt BEFORE human_review_node to ask for prescription confirmation
    return graph.compile(checkpointer=memory, interrupt_before=["human_review_node"])

agent = create_doctor_agent()

# ══════════════════════════════════════════════════════
# GRADIO INTERFACE
# ══════════════════════════════════════════════════════

def respond(user_message: str, chat_history: list):
    if not user_message.strip():
        return "", chat_history
    
    chat_history.append({"role": "user", "content": user_message})
    
    config = {"configurable": {"thread_id": "session_1"}}
    
    # 1. Check if graph is currently PAUSED waiting for human input
    current_state = agent.get_state(config)
    if current_state.next and "human_review_node" in current_state.next:
        # The user just provided their confirmation (Yes/No)
        # Update the state with this feedback
        agent.update_state(config, {"human_prescription_confirmation": user_message}, as_node="research")
        
        # Resume the graph
        try:
            result = agent.invoke(None, config)
            # Add all new AI messages to chat history
            # We look at the difference between old state and new state messages
            new_msgs = result["messages"][-2:] # Usually the review node message and the final prescription
            for msg in new_msgs:
                 if isinstance(msg, AIMessage):
                     chat_history.append({"role": "assistant", "content": msg.content})
        except Exception as e:
            chat_history.append({"role": "assistant", "content": f"Error resuming: {e}"})
        
        return "", chat_history
        
    # 2. If not paused, it's a new request. Run from START.
    # Note: For a real multi-turn chat, we'd persist thread_ids per user session.
    # Here we reset thread_id state for simplicity of demo if it's a new query.
    import uuid
    new_thread = str(uuid.uuid4())
    config = {"configurable": {"thread_id": new_thread}}
    
    initial_state = {
        "messages": [HumanMessage(content=user_message)],
        "human_prescription_confirmation": None
    }
    
    try:
        result = agent.invoke(initial_state, config)
        
        # Add all intermediate messages (diagnosis, research) to history
        for msg in result["messages"]:
            if isinstance(msg, AIMessage):
                chat_history.append({"role": "assistant", "content": msg.content})
                
        # 3. Check if graph paused after invoke
        current_state = agent.get_state(config)
        if current_state.next and "human_review_node" in current_state.next:
            drugs = current_state.values.get("proposed_drugs", [])
            pause_msg = f"⚠️ **HUMAN IN THE LOOP REQUIRED** ⚠️\n\nThe AI suggests prescribing: **{', '.join(drugs)}**.\n\nBecause this is a dangerous/prescription-only medication, I must ask: **Do you have a valid doctor's prescription for this? (Type Yes or No)**"
            chat_history.append({"role": "assistant", "content": pause_msg})
            # Save the thread_id globally for Gradio state so we can resume it next turn
            global _last_thread_id
            _last_thread_id = new_thread
            
    except Exception as e:
        chat_history.append({"role": "assistant", "content": f"⚠️ Error: {e}"})

    return "", chat_history

# Simple global to hold the thread ID across Gradio function calls for the demo
_last_thread_id = "session_1"

def respond_with_state(user_message: str, chat_history: list):
    # Wrapper to inject the correct thread_id
    global _last_thread_id
    
    if not user_message.strip():
        return "", chat_history
        
    chat_history.append({"role": "user", "content": user_message})
    config = {"configurable": {"thread_id": _last_thread_id}}
    
    current_state = agent.get_state(config)
    if current_state.next and "human_review_node" in current_state.next:
        # Resume
        agent.update_state(config, {"human_prescription_confirmation": user_message}, as_node="research")
        try:
            result = agent.invoke(None, config)
            # Find the new messages (everything after the user's input)
            # The last few messages in the state will be the output
            # Specifically, the human_review_node output and prescribe_node output
            for msg in result["messages"]:
                 if isinstance(msg, AIMessage) and msg.content not in [m["content"] for m in chat_history]:
                     chat_history.append({"role": "assistant", "content": msg.content})
        except Exception as e:
            chat_history.append({"role": "assistant", "content": f"Error resuming: {e}"})
    else:
        # New run
        import uuid
        _last_thread_id = str(uuid.uuid4())
        config = {"configurable": {"thread_id": _last_thread_id}}
        initial_state = {
            "messages": [HumanMessage(content=user_message)],
            "human_prescription_confirmation": None
        }
        try:
            result = agent.invoke(initial_state, config)
            # Add initial messages
            for msg in result["messages"]:
                if isinstance(msg, AIMessage) and msg.content not in [m["content"] for m in chat_history]:
                    chat_history.append({"role": "assistant", "content": msg.content})
            
            # Check pause
            current_state = agent.get_state(config)
            if current_state.next and "human_review_node" in current_state.next:
                drugs = current_state.values.get("proposed_drugs", [])
                pause_msg = f"⚠️ **HUMAN IN THE LOOP REQUIRED** ⚠️\n\nThe AI suggests prescribing: **{', '.join(drugs)}**.\n\nBecause this is a dangerous/prescription-only medication, I must ask: **Do you have a valid physical doctor's prescription for this? (Type Yes or No)**"
                chat_history.append({"role": "assistant", "content": pause_msg})
        except Exception as e:
            chat_history.append({"role": "assistant", "content": f"⚠️ Error: {e}"})

    return "", chat_history

CUSTOM_CSS = """
body { background-color: #f0fdf4 !important; }
.main-header { text-align: center; color: #166534; padding: 20px; font-family: sans-serif;}
"""

with gr.Blocks(title="Dear Doctor AI") as demo:
    gr.HTML("<div class='main-header'><h1>🩺 Dear Doctor AI</h1><p>Your AI Diagnostic & Prescription Assistant with Human-in-the-Loop Safety</p></div>")
    
    chatbot = gr.Chatbot(height=500)
    msg_box = gr.Textbox(placeholder="Describe your symptoms (e.g. 'I have a mild headache' or 'I need Amoxicillin for an infection')", show_label=False)
    
    msg_box.submit(respond_with_state, [msg_box, chatbot], [msg_box, chatbot])

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8080))
    demo.launch(server_name="0.0.0.0", server_port=port, css=CUSTOM_CSS)
