import os
from typing import Dict, Any
from langchain_core.prompts import ChatPromptTemplate
from langchain_deepseek import ChatDeepSeek
from pydantic import BaseModel, Field

def get_llm():
    api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    if not api_key or api_key == "your_deepseek_api_key_here":
        raise ValueError("DEEPSEEK_API_KEY is not set in the environment.")
    return ChatDeepSeek(model="deepseek-chat", temperature=0.0, max_tokens=1000)

class ATSScoreResult(BaseModel):
    score: int = Field(ge=0, le=100, description="The ATS match score from 0 to 100")
    matching_keywords: list[str] = Field(description="Important keywords from the JD that ARE found in the resume")
    missing_keywords: list[str] = Field(description="Important keywords from the JD that are MISSING from the resume")
    reasoning: str = Field(description="A brief 2-sentence explanation of the score")

ats_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert ATS (Applicant Tracking System) algorithm and senior technical recruiter. Your task is to rigorously evaluate a candidate's resume against a Job Description. Be highly critical and analytical."),
    ("human", "Job Description:\n{jd}\n\nCandidate Resume:\n{resume}\n\nCalculate the ATS compatibility score and identify missing/matching keywords.")
])

def run_ats_scoring_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    print("[ATS Scoring Agent] Initializing ATS evaluation...")
    
    resume_text = state.get("resume_text", "")
    job_description = state.get("job_description", "")
    
    if not resume_text or not job_description:
        print("[ATS Scoring Agent] ERROR: Missing resume or job description.")
        state["ats_score"] = 0
        state["improvement_suggestions"] = ["Provide both a resume and a job description to get a score."]
        return state
        
    try:
        print("[ATS Scoring Agent] Analyzing texts via LLM...")
        llm = get_llm()
        chain = ats_prompt | llm.with_structured_output(ATSScoreResult)
        
        result = chain.invoke({
            "jd": job_description,
            "resume": resume_text
        })
        
        print(f"[ATS Scoring Agent] Evaluation complete. Score: {result.score}/100")
        
        # Update global state
        state["ats_score"] = result.score
        
        # We store the missing keywords in improvement suggestions for now
        # The Improvement Agent will expand on this later
        suggestions = []
        if result.missing_keywords:
            suggestions.append(f"Missing crucial keywords: {', '.join(result.missing_keywords)}")
        suggestions.append(f"Analysis: {result.reasoning}")
        
        state["improvement_suggestions"] = suggestions
        
    except ValueError as ve:
        print(f"[ATS Scoring Agent] Configuration Error: {ve}")
    except Exception as e:
        print(f"[ATS Scoring Agent] Error calculating ATS score: {e}")
        
    return state
