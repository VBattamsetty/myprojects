"use client";

import React, { useState } from "react";

export default function SearchPage() {
  const [role, setRole] = useState("AI Developer");
  const [location, setLocation] = useState("Remote");
  const [loading, setLoading] = useState(false);
  const [jobs, setJobs] = useState<any[]>([]);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      // In production, this would point to the FastAPI backend URL
      const response = await fetch("http://127.0.0.1:8000/api/jobs/search", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ role, location }),
      });
      
      const data = await response.json();
      if (data.status === "success") {
        setJobs(data.data);
      }
    } catch (error) {
      console.error("Error searching jobs:", error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen p-8 flex flex-col items-center">
      <header className="w-full max-w-6xl mb-12">
        <h1 className="text-3xl font-bold tracking-tight bg-gradient-to-r from-brand to-emerald-400 bg-clip-text text-transparent">
          Augustus.in // Search
        </h1>
      </header>

      <section className="w-full max-w-4xl text-center mb-12">
        <h2 className="text-4xl font-extrabold tracking-tight mb-4">
          Find Your Next Role
        </h2>
        <p className="text-gray-400">Our Agent will scour the web for exactly what you want.</p>
      </section>

      {/* Search Form */}
      <form onSubmit={handleSearch} className="glass-panel p-6 rounded-2xl w-full max-w-2xl flex flex-col sm:flex-row gap-4 mb-12">
        <div className="flex-1">
          <label className="block text-sm font-medium text-gray-400 mb-1">Role</label>
          <input 
            type="text" 
            value={role}
            onChange={(e) => setRole(e.target.value)}
            className="w-full bg-background border border-border rounded-lg px-4 py-2 text-white focus:outline-none focus:border-brand transition-colors"
            required
          />
        </div>
        <div className="flex-1">
          <label className="block text-sm font-medium text-gray-400 mb-1">Location</label>
          <input 
            type="text" 
            value={location}
            onChange={(e) => setLocation(e.target.value)}
            className="w-full bg-background border border-border rounded-lg px-4 py-2 text-white focus:outline-none focus:border-brand transition-colors"
            required
          />
        </div>
        <div className="flex items-end">
          <button 
            type="submit" 
            disabled={loading}
            className="w-full sm:w-auto px-6 py-2 bg-brand text-background font-semibold rounded-lg hover:bg-cyan-300 transition-colors disabled:opacity-50 h-[42px]"
          >
            {loading ? "Searching..." : "Search"}
          </button>
        </div>
      </form>

      {/* Results Grid */}
      <section className="w-full max-w-6xl grid grid-cols-1 md:grid-cols-2 gap-6">
        {loading && (
          <div className="col-span-full text-center text-gray-400 py-12">
            <div className="animate-pulse flex flex-col items-center">
              <div className="w-12 h-12 border-4 border-brand border-t-transparent rounded-full animate-spin mb-4"></div>
              <p>Agent is scanning job boards...</p>
            </div>
          </div>
        )}

        {!loading && jobs.length === 0 && (
          <div className="col-span-full text-center text-gray-500 py-12">
            No results yet. Enter a role and location to begin.
          </div>
        )}

        {!loading && jobs.map((job, idx) => (
          <div key={idx} className="glass-panel glass-panel-hover p-6 rounded-2xl flex flex-col gap-3">
            <div className="flex justify-between items-start">
              <h3 className="text-xl font-semibold text-white">{job.title}</h3>
              <span className="px-3 py-1 bg-surface rounded-full text-xs text-gray-300 border border-border">
                {job.location}
              </span>
            </div>
            <p className="text-brand font-medium">{job.company}</p>
            <p className="text-sm text-gray-400 line-clamp-2">{job.summary}</p>
            <div className="mt-auto pt-4">
              <a href={job.url} target="_blank" rel="noopener noreferrer" className="text-sm font-medium text-brand hover:underline">
                View Posting &rarr;
              </a>
            </div>
          </div>
        ))}
      </section>
    </main>
  );
}
