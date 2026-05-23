from typing import Dict, Any, TypedDict, Annotated
import operator
from langgraph.graph import StateGraph, START, END

# Define the Global State that agents will pass around
class JobSeekerState(TypedDict):
    user_id: str
    current_phase: str
    search_params: Dict[str, Any]
    search_results: list[Dict[str, Any]]
    resume_text: str
    job_description: str
    ats_score: int
    improvement_suggestions: list[str]
    human_approved: bool
    pdf_url: str

# --- Agent Node Functions ---

def login_agent(state: JobSeekerState):
    print("Login Agent: Authenticating user and loading profile...")
    state["current_phase"] = "auth_complete"
    return state

from app.agents.job_search import run_job_search_agent

def job_search_agent(state: JobSeekerState):
    # Delegate to the specialized job search module
    return run_job_search_agent(state)

from app.agents.ats_scoring import run_ats_scoring_agent

def ats_scoring_agent(state: JobSeekerState):
    # Delegate to the specialized ATS Scoring module
    return run_ats_scoring_agent(state)

from app.agents.ats_improvement import run_ats_improvement_agent

def ats_improvement_agent(state: JobSeekerState):
    # Delegate to specialized ATS Improvement module
    return run_ats_improvement_agent(state)

from app.agents.pdf_generator import run_pdf_generator_agent

def generate_pdf_agent(state: JobSeekerState):
    # Delegate to specialized PDF Generator module
    return run_pdf_generator_agent(state)

# --- Routing logic for Human in the Loop ---

def should_generate_pdf(state: JobSeekerState):
    """Router that checks if the human approved the ATS improvements."""
    if state.get("human_approved", False):
        return "generate_pdf_agent"
    else:
        return "wait_for_human"

# --- Build the Graph ---

workflow = StateGraph(JobSeekerState)

# Add nodes
workflow.add_node("login_agent", login_agent)
workflow.add_node("job_search_agent", job_search_agent)
workflow.add_node("ats_scoring_agent", ats_scoring_agent)
workflow.add_node("ats_improvement_agent", ats_improvement_agent)
workflow.add_node("generate_pdf_agent", generate_pdf_agent)
workflow.add_node("wait_for_human", lambda x: x) # No-op node for pausing

# Define Edges
workflow.add_edge(START, "login_agent")
workflow.add_edge("login_agent", "job_search_agent")
workflow.add_edge("job_search_agent", "ats_scoring_agent")
workflow.add_edge("ats_scoring_agent", "ats_improvement_agent")

# Conditional Edge for HITL approval
workflow.add_conditional_edges(
    "ats_improvement_agent",
    should_generate_pdf,
    {
        "generate_pdf_agent": "generate_pdf_agent",
        "wait_for_human": "wait_for_human"
    }
)

workflow.add_edge("generate_pdf_agent", END)

# Compile the graph
# Note: In a real environment, you pass a checkpointer for HITL
# app = workflow.compile(checkpointer=MemorySaver())
app = workflow.compile()
