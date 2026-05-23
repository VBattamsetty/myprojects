from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any

# Create the FastAPI app
app = FastAPI(
    title="Augustus.in - Multi-Agent Job Seeker API",
    description="Backend API powering the LangGraph agents for Augustus.in",
    version="1.0.0"
)

# Allow CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.agents.job_search import run_job_search_agent
from app.agents.ats_scoring import run_ats_scoring_agent
from app.agents.ats_improvement import run_ats_improvement_agent
from app.agents.pdf_generator import run_pdf_generator_agent

class SearchRequest(BaseModel):
    role: str
    location: str

class ATSRequest(BaseModel):
    resume_text: str
    job_description: str

class ImproveRequest(BaseModel):
    resume_text: str
    job_description: str
    improvement_suggestions: list[str]

class PDFRequest(BaseModel):
    suggested_resume_text: str
    user_id: str = "default_user"

@app.get("/")
async def root():
    return {"message": "Welcome to the Augustus.in API. System is online."}

@app.post("/api/jobs/search")
async def api_job_search(req: SearchRequest):
    state = {"search_params": {"role": req.role, "location": req.location}}
    new_state = run_job_search_agent(state)
    return {"status": "success", "data": new_state.get("search_results", [])}

from fastapi import UploadFile, Form, File
from typing import Optional
from app.utils.extractors import extract_text_from_pdf, scrape_text_from_url

@app.post("/api/ats/score")
async def api_ats_score(
    resume_text: Optional[str] = Form(""),
    job_description: Optional[str] = Form(""),
    jd_url: Optional[str] = Form(""),
    resume_file: Optional[UploadFile] = File(None),
    jd_file: Optional[UploadFile] = File(None)
):
    # Parse Resume
    final_resume_text = resume_text
    if resume_file and resume_file.filename:
        file_bytes = await resume_file.read()
        final_resume_text = extract_text_from_pdf(file_bytes)
        
    # Parse Job Description
    final_jd_text = job_description
    if jd_file and jd_file.filename:
        file_bytes = await jd_file.read()
        final_jd_text = extract_text_from_pdf(file_bytes)
    elif jd_url:
        final_jd_text = scrape_text_from_url(jd_url)

    state = {
        "resume_text": final_resume_text,
        "job_description": final_jd_text
    }
    
    new_state = run_ats_scoring_agent(state)
    return {
        "status": "success",
        "score": new_state.get("ats_score", 0),
        "suggestions": new_state.get("improvement_suggestions", []),
        "extracted_resume": final_resume_text, # Send back extracted text so the UI knows what was parsed
        "extracted_jd": final_jd_text
    }

@app.post("/api/ats/improve")
async def api_ats_improve(req: ImproveRequest):
    state = {
        "resume_text": req.resume_text,
        "job_description": req.job_description,
        "improvement_suggestions": req.improvement_suggestions
    }
    new_state = run_ats_improvement_agent(state)
    return {
        "status": "success",
        "suggested_resume_text": new_state.get("suggested_resume_text", ""),
        "changes_made": new_state.get("improvement_suggestions", [])
    }

@app.post("/api/ats/pdf")
async def api_ats_pdf(req: PDFRequest):
    state = {
        "user_id": req.user_id,
        "suggested_resume_text": req.suggested_resume_text
    }
    new_state = run_pdf_generator_agent(state)
    return {"status": "success", "pdf_url": new_state.get("pdf_url", "")}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
