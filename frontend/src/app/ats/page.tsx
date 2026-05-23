"use client";

import React, { useState, useRef } from "react";

export default function ATSPage() {
  // JD State
  const [jdMode, setJdMode] = useState<"text" | "url" | "file">("text");
  const [jobDescription, setJobDescription] = useState("");
  const [jdUrl, setJdUrl] = useState("");
  const [jdFile, setJdFile] = useState<File | null>(null);

  // Resume State
  const [resumeMode, setResumeMode] = useState<"text" | "file">("text");
  const [resumeText, setResumeText] = useState("");
  const [resumeFile, setResumeFile] = useState<File | null>(null);

  // Output State
  const [scoreData, setScoreData] = useState<any>(null);
  const [loadingScore, setLoadingScore] = useState(false);
  
  // HITL State
  const [improvedResume, setImprovedResume] = useState("");
  const [changesMade, setChangesMade] = useState<string[]>([]);
  const [loadingImprovement, setLoadingImprovement] = useState(false);
  const [pdfUrl, setPdfUrl] = useState("");

  const handleScore = async () => {
    setLoadingScore(true);
    setScoreData(null);
    setImprovedResume("");
    
    try {
      const formData = new FormData();
      if (resumeMode === "text") formData.append("resume_text", resumeText);
      if (resumeMode === "file" && resumeFile) formData.append("resume_file", resumeFile);
      
      if (jdMode === "text") formData.append("job_description", jobDescription);
      if (jdMode === "url") formData.append("jd_url", jdUrl);
      if (jdMode === "file" && jdFile) formData.append("jd_file", jdFile);

      const response = await fetch("http://127.0.0.1:8000/api/ats/score", {
        method: "POST",
        body: formData, // Notice no Content-Type header so browser sets multipart boundary
      });
      
      const data = await response.json();
      if (data.status === "success") {
        setScoreData(data);
        // We sync the raw text back so the Improvement agent uses the correctly parsed text
        setResumeText(data.extracted_resume || resumeText);
        setJobDescription(data.extracted_jd || jobDescription);
      }
    } catch (error) {
      console.error("Error scoring:", error);
    } finally {
      setLoadingScore(false);
    }
  };

  const handleImprove = async () => {
    setLoadingImprovement(true);
    try {
      const response = await fetch("http://127.0.0.1:8000/api/ats/improve", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ 
          resume_text: resumeText, 
          job_description: jobDescription,
          improvement_suggestions: scoreData.suggestions
        }),
      });
      const data = await response.json();
      if (data.status === "success") {
        setImprovedResume(data.suggested_resume_text);
        setChangesMade(data.changes_made);
      }
    } catch (error) {
      console.error("Error improving:", error);
    } finally {
      setLoadingImprovement(false);
    }
  };

  const handleApproveAndGeneratePDF = async () => {
    try {
      const response = await fetch("http://127.0.0.1:8000/api/ats/pdf", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ 
          suggested_resume_text: improvedResume,
          user_id: "demo_user"
        }),
      });
      const data = await response.json();
      if (data.status === "success") {
        setPdfUrl("http://127.0.0.1:8000" + data.pdf_url);
        alert(`PDF Generated successfully! URL: ${data.pdf_url}`);
      }
    } catch (error) {
      console.error("Error generating PDF:", error);
    }
  };

  return (
    <main className="min-h-screen p-8 flex flex-col items-center">
      <header className="w-full max-w-6xl mb-8">
        <h1 className="text-3xl font-bold tracking-tight bg-gradient-to-r from-purple-400 to-brand bg-clip-text text-transparent">
          Augustus.in // ATS Optimizer V2
        </h1>
      </header>

      <div className="w-full max-w-6xl grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Left Column: Input */}
        <div className="flex flex-col gap-6">
          
          {/* Job Description Input */}
          <div className="glass-panel rounded-2xl flex flex-col overflow-hidden">
            <div className="flex border-b border-border bg-black/20">
              <button onClick={() => setJdMode("text")} className={`flex-1 py-3 text-sm font-medium ${jdMode === "text" ? "text-brand border-b-2 border-brand" : "text-gray-400"}`}>Paste Text</button>
              <button onClick={() => setJdMode("url")} className={`flex-1 py-3 text-sm font-medium ${jdMode === "url" ? "text-brand border-b-2 border-brand" : "text-gray-400"}`}>Job Link</button>
              <button onClick={() => setJdMode("file")} className={`flex-1 py-3 text-sm font-medium ${jdMode === "file" ? "text-brand border-b-2 border-brand" : "text-gray-400"}`}>Upload PDF</button>
            </div>
            <div className="p-6">
              <h2 className="text-xl font-semibold mb-4">1. Job Description</h2>
              {jdMode === "text" && (
                <textarea className="w-full h-32 bg-background border border-border rounded-lg p-4 text-sm text-gray-300 focus:outline-none focus:border-purple-400" placeholder="Paste the JD here..." value={jobDescription} onChange={(e) => setJobDescription(e.target.value)} />
              )}
              {jdMode === "url" && (
                <input type="url" className="w-full bg-background border border-border rounded-lg p-4 text-sm text-gray-300 focus:outline-none focus:border-purple-400" placeholder="https://linkedin.com/jobs/view/..." value={jdUrl} onChange={(e) => setJdUrl(e.target.value)} />
              )}
              {jdMode === "file" && (
                <input type="file" accept=".pdf" className="w-full text-sm text-gray-400 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-brand/20 file:text-brand hover:file:bg-brand/30" onChange={(e) => setJdFile(e.target.files?.[0] || null)} />
              )}
            </div>
          </div>

          {/* Resume Input */}
          <div className="glass-panel rounded-2xl flex flex-col overflow-hidden">
            <div className="flex border-b border-border bg-black/20">
              <button onClick={() => setResumeMode("text")} className={`flex-1 py-3 text-sm font-medium ${resumeMode === "text" ? "text-brand border-b-2 border-brand" : "text-gray-400"}`}>Paste Text</button>
              <button onClick={() => setResumeMode("file")} className={`flex-1 py-3 text-sm font-medium ${resumeMode === "file" ? "text-brand border-b-2 border-brand" : "text-gray-400"}`}>Upload PDF</button>
            </div>
            <div className="p-6">
              <h2 className="text-xl font-semibold mb-4">2. Your Resume</h2>
              {resumeMode === "text" && (
                <textarea className="w-full h-48 bg-background border border-border rounded-lg p-4 text-sm text-gray-300 focus:outline-none focus:border-purple-400" placeholder="Paste your current resume text here..." value={resumeText} onChange={(e) => setResumeText(e.target.value)} />
              )}
              {resumeMode === "file" && (
                <div className="border-2 border-dashed border-border rounded-lg p-8 text-center flex flex-col items-center justify-center">
                  <input type="file" accept=".pdf" className="w-full text-sm text-gray-400 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-brand/20 file:text-brand hover:file:bg-brand/30" onChange={(e) => setResumeFile(e.target.files?.[0] || null)} />
                  <p className="mt-4 text-xs text-gray-500">Only PDF files are supported</p>
                </div>
              )}
            </div>
          </div>

          <button 
            onClick={handleScore}
            disabled={loadingScore}
            className="w-full py-4 bg-purple-500 text-white font-bold rounded-xl hover:bg-purple-400 transition-colors disabled:opacity-50"
          >
            {loadingScore ? "Agent is Scraping & Scoring..." : "Calculate ATS Match Score"}
          </button>
        </div>

        {/* Right Column: Output & Action */}
        <div className="flex flex-col gap-6">
          {scoreData && (
            <div className="glass-panel p-6 rounded-2xl flex flex-col gap-4 border-l-4 border-l-purple-500">
              <div className="flex justify-between items-center">
                <h2 className="text-xl font-semibold">ATS Compatibility</h2>
                <div className="text-4xl font-extrabold text-brand">{scoreData.score}%</div>
              </div>
              
              <div className="mt-4">
                <h3 className="text-sm font-medium text-gray-400 uppercase tracking-wider mb-2">Agent Analysis & Missing Keywords</h3>
                <ul className="list-disc pl-5 text-sm text-gray-300 space-y-1">
                  {scoreData.suggestions.map((s: string, i: number) => (
                    <li key={i}>{s}</li>
                  ))}
                </ul>
              </div>

              {!improvedResume && (
                <button 
                  onClick={handleImprove}
                  disabled={loadingImprovement}
                  className="mt-4 w-full py-3 bg-brand/20 text-brand font-semibold rounded-lg hover:bg-brand/30 transition-colors border border-brand/50 disabled:opacity-50"
                >
                  {loadingImprovement ? "Agent is rewriting..." : "Auto-Optimize Resume (HITL)"}
                </button>
              )}
            </div>
          )}

          {/* HITL Diff Viewer / Approval */}
          {improvedResume && (
            <div className="glass-panel p-6 rounded-2xl flex flex-col gap-4 border-l-4 border-l-success">
              <h2 className="text-xl font-semibold text-success flex items-center gap-2">
                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" /></svg>
                Resume Optimized
              </h2>
              
              <div className="text-sm text-gray-300 mb-2">
                <p className="font-medium text-white mb-1">Changes Made:</p>
                <ul className="list-disc pl-5 space-y-1">
                  {changesMade.map((c, i) => <li key={i}>{c}</li>)}
                </ul>
              </div>

              <div className="w-full h-64 bg-background border border-success/30 rounded-lg p-4 text-sm text-gray-300 overflow-y-auto">
                <pre className="whitespace-pre-wrap font-sans">{improvedResume}</pre>
              </div>

              <p className="text-xs text-gray-400 italic text-center mt-2">
                Human-in-the-loop: Please review the changes before generating the final PDF.
              </p>

              <button 
                onClick={handleApproveAndGeneratePDF}
                className="w-full py-4 bg-success text-background font-bold rounded-xl hover:bg-emerald-400 transition-colors shadow-[0_0_15px_rgba(16,185,129,0.4)]"
              >
                Approve & Generate PDF
              </button>
              
              {pdfUrl && (
                <div className="text-center mt-2 text-sm text-brand">
                  PDF Generated! In a real app, this would trigger a download.
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </main>
  );
}
