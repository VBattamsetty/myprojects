import os
from typing import Dict, Any
from langchain_core.prompts import ChatPromptTemplate
from langchain_deepseek import ChatDeepSeek
from pydantic import BaseModel, Field

def get_llm():
    api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    if not api_key or api_key == "your_deepseek_api_key_here":
        raise ValueError("DEEPSEEK_API_KEY is not set in the environment.")
    return ChatDeepSeek(model="deepseek-chat", temperature=0.2, max_tokens=40000)

class ATSImprovement(BaseModel):
    suggested_resume_text: str = Field(description="The complete rewritten resume incorporating the missing keywords naturally.")
    changes_made: list[str] = Field(description="A list explaining exactly what was changed (e.g. 'Added Python to skills section')")

improvement_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an elite Resume Writer and Career Coach. Your job is to rewrite a candidate's resume so that it explicitly includes missing keywords necessary for an ATS system to pass them. Do not lie or invent experience; weave the keywords naturally into existing experience or a summary section."),
    ("human", "Original Resume:\n{resume}\n\nJob Description:\n{jd}\n\nMissing Keywords identified by ATS:\n{missing_keywords}\n\nRewrite the resume to include these missing keywords naturally and list the changes made.")
])

def run_ats_improvement_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    print("[ATS Improvement Agent] Generating resume improvements...")
    
    resume_text = state.get("resume_text", "")
    job_description = state.get("job_description", "")
    improvement_suggestions = state.get("improvement_suggestions", [])
    
    if not resume_text or not improvement_suggestions:
        print("[ATS Improvement Agent] ERROR: Missing resume text or suggestions.")
        return state
        
    try:
        llm = get_llm()
        chain = improvement_prompt | llm.with_structured_output(ATSImprovement)
        
        # Pass missing keywords from the previous agent
        result = chain.invoke({
            "resume": resume_text,
            "jd": job_description,
            "missing_keywords": "\n".join(improvement_suggestions)
        })
        
        if not result:
            print("[ATS Improvement Agent] WARNING: LLM returned None (likely schema parsing failure or token truncation).")
            # Fallback to prevent crash
            state["suggested_resume_text"] = "Error: The AI Agent failed to format the response correctly. The resume may be too long for the current token limit, or the prompt needs refinement."
            state["improvement_suggestions"] = ["Failed to parse response"]
            state["human_approved"] = False
            return state

        print("[ATS Improvement Agent] Resume successfully rewritten.")
        
        # In a real HITL workflow, we save the suggested text separately 
        # and wait for human approval before overwriting `resume_text`.
        state["suggested_resume_text"] = result.suggested_resume_text
        state["improvement_suggestions"] = result.changes_made
        
        # We explicitly set human_approved to False to pause the LangGraph workflow
        state["human_approved"] = False
        
    except Exception as e:
        print(f"[ATS Improvement Agent] Error generating improvements: {e}")
        
    return state
