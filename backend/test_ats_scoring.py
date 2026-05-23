import os
from dotenv import load_dotenv
from app.agents.ats_scoring import run_ats_scoring_agent

load_dotenv()

def test_ats_scoring():
    print("=== Testing Augustus.in ATS Scoring Agent ===")
    
    # Check for API key
    if not os.getenv("DEEPSEEK_API_KEY") or os.getenv("DEEPSEEK_API_KEY") == "your_deepseek_api_key_here":
        print("ERROR: DEEPSEEK_API_KEY is not set in .env")
        return

    # Mock initial state
    state = {
        "user_id": "test_user_1",
        "current_phase": "job_search_complete",
        "search_params": {},
        "search_results": [],
        "resume_text": """
        John Doe
        Software Engineer
        Skills: Python, JavaScript, HTML, CSS, React
        Experience: 
        - 3 years building web applications using React and Node.js.
        - Designed REST APIs and integrated third-party services.
        """,
        "job_description": """
        We are looking for a Backend Python Developer.
        Requirements:
        - Strong experience with Python and FastAPI.
        - Knowledge of LangChain or AI agent frameworks.
        - Familiarity with PostgreSQL and Docker.
        - React experience is a plus.
        """,
        "ats_score": 0,
        "improvement_suggestions": [],
        "human_approved": False,
        "pdf_url": ""
    }

    print("Running LLM Evaluation against the Resume and JD...")
    print("-" * 50)
    
    # Run the agent directly for testing
    new_state = run_ats_scoring_agent(state)
    
    print("-" * 50)
    print(f"Final ATS Score: {new_state['ats_score']}/100")
    print("Suggestions/Analysis:")
    for suggestion in new_state.get("improvement_suggestions", []):
        print(f"- {suggestion}")

if __name__ == "__main__":
    test_ats_scoring()
