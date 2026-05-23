import os
from dotenv import load_dotenv
from app.agents.graph import workflow
from app.agents.job_search import run_job_search_agent

load_dotenv()

def test_job_search():
    print("=== Testing Augustus.in Job Search Agent ===")
    
    # Check for API key
    if not os.getenv("DEEPSEEK_API_KEY") or os.getenv("DEEPSEEK_API_KEY") == "your_deepseek_api_key_here":
        print("ERROR: DEEPSEEK_API_KEY is not set in .env")
        print("Please set your API key to test the LLM extraction.")
        return

    # Mock initial state
    state = {
        "user_id": "test_user_1",
        "current_phase": "auth_complete",
        "search_params": {
            "role": "Frontend Developer React",
            "location": "Remote"
        },
        "search_results": [],
        "resume_text": "",
        "job_description": "",
        "ats_score": 0,
        "improvement_suggestions": [],
        "human_approved": False,
        "pdf_url": ""
    }

    print(f"Target Role: {state['search_params']['role']}")
    print(f"Target Location: {state['search_params']['location']}")
    print("-" * 50)
    
    # Run the agent directly for testing
    new_state = run_job_search_agent(state)
    
    print("-" * 50)
    print("Extracted Structured Results:")
    for i, job in enumerate(new_state.get("search_results", [])):
        print(f"\n{i+1}. {job['title']} @ {job['company']}")
        print(f"   Location: {job['location']}")
        print(f"   Summary : {job['summary']}")
        print(f"   URL     : {job['url']}")

if __name__ == "__main__":
    test_job_search()
