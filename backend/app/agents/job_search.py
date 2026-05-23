import os
from typing import Dict, Any
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_deepseek import ChatDeepSeek
from langchain_community.tools import DuckDuckGoSearchResults
from pydantic import BaseModel, Field

# Load environment variables
env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), ".env")
load_dotenv(env_path)

# We need an LLM. We will use DeepSeek as previously used by the user, or fallback to an error message
def get_llm():
    api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    if not api_key or api_key == "your_deepseek_api_key_here":
        raise ValueError("DEEPSEEK_API_KEY is not set in the environment.")
    return ChatDeepSeek(model="deepseek-chat", temperature=0.1, max_tokens=1000)

class JobListing(BaseModel):
    title: str = Field(description="The job title")
    company: str = Field(description="The hiring company")
    location: str = Field(description="Job location or 'Remote'")
    url: str = Field(description="Link to the job posting")
    summary: str = Field(description="A brief 1-sentence summary of the role")

class JobSearchResults(BaseModel):
    jobs: list[JobListing] = Field(description="List of found job postings")

# Create a prompt for the LLM to extract jobs from search text
extract_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an elite AI Job Search Agent. Your goal is to extract real job postings from the provided raw web search results. For each job posting, you MUST use the exact URL from the corresponding 'Link' field. Do not hallucinate or change the URL."),
    ("human", "User's Search Params: {params}\n\nRaw Web Search Results:\n{raw_text}\n\nExtract the jobs into the structured format.")
])

def run_job_search_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    print("[Job Search Agent] Initiating web search...")
    
    search_params = state.get("search_params", {})
    role = search_params.get("role", "Software Engineer")
    location = search_params.get("location", "Remote")
    
    # Formulate a search query targeting actual job detail pages
    query = f"{role} jobs in {location} (site:linkedin.com/jobs/view/ OR site:indeed.com/viewjob OR site:indeed.com/rc/clk)"
    print(f"[Job Search Agent] Executing query: {query}")
    
    try:
        from langchain_community.utilities import GoogleSerperAPIWrapper
        import os
        
        # Check for Serper API Key
        serper_key = os.getenv("SERPER_API_KEY", "").strip()
        if not serper_key or serper_key == "your_serper_api_key_here":
            print("[Job Search Agent] ERROR: SERPER_API_KEY is missing!")
            state["search_results"] = [
                {"title": "Action Required: Add SERPER_API_KEY", "company": "Augustus.in System", "location": "Backend", "url": "#", "summary": "To get real Google search results, please add your SERPER_API_KEY to the backend/.env file and restart the server."}
            ]
            return state
            
        search_tool = GoogleSerperAPIWrapper(serper_api_key=serper_key)
        
        # Perform Web Search and retrieve structured results containing URLs
        search_results = search_tool.results(query)
        organic = search_results.get("organic", [])
        
        formatted_results = []
        for idx, res in enumerate(organic):
            title = res.get("title", "")
            link = res.get("link", "")
            snippet = res.get("snippet", "")
            formatted_results.append(
                f"Job Listing #{idx+1}:\n"
                f"Title: {title}\n"
                f"Link: {link}\n"
                f"Snippet: {snippet}"
            )
        raw_text = "\n\n".join(formatted_results)
        
        print("[Job Search Agent] Web search completed. Extracting structured data...")
        
        # Use LLM to structure the messy web text
        llm = get_llm()
        chain = extract_prompt | llm.with_structured_output(JobSearchResults)
        
        structured_output = chain.invoke({
            "params": f"Role: {role}, Location: {location}",
            "raw_text": raw_text
        })
        
        # Convert pydantic models to dicts for the state
        jobs = [job.model_dump() for job in structured_output.jobs]
        state["search_results"] = jobs
        print(f"[Job Search Agent] Successfully extracted {len(jobs)} jobs.")
        
    except ImportError as ie:
        print(f"[Job Search Agent] Dependency Error: {ie}. Falling back to mock data.")
        state["search_results"] = [
            {"title": f"Senior {role}", "company": "Tech Innovators Inc", "location": location, "url": "https://example.com/job1", "summary": "Exciting role with AI agents."},
            {"title": f"Lead {role}", "company": "Global Data Corp", "location": location, "url": "https://example.com/job2", "summary": "Build the future of software."}
        ]
    except ValueError as ve:
        print(f"[Job Search Agent] Configuration Error: {ve}")
        state["search_results"] = []
    except Exception as e:
        print(f"[Job Search Agent] Error executing search: {e}. Falling back to mock data.")
        state["search_results"] = [
            {"title": f"Senior {role}", "company": "Mock Tech Inc", "location": location, "url": "https://example.com/mock", "summary": "Mock data provided due to search engine rate limits/errors."}
        ]
        
    return state
