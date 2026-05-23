import React from "react";
import Link from "next/link";

export default function Home() {
  return (
    <main className="min-h-screen p-8 flex flex-col items-center">
      {/* Header */}
      <header className="w-full max-w-6xl flex justify-between items-center mb-12">
        <h1 className="text-3xl font-bold tracking-tight bg-gradient-to-r from-brand to-emerald-400 bg-clip-text text-transparent">
          Augustus.in
        </h1>
        <div className="flex gap-4">
          <Link href="/ats" className="px-4 py-2 text-sm font-medium glass-panel rounded-lg hover:bg-surface-hover transition-colors">
            Optimize Resume
          </Link>
          <Link href="/search" className="px-4 py-2 text-sm font-medium bg-brand text-background rounded-lg hover:bg-cyan-300 transition-colors shadow-[0_0_15px_rgba(0,229,255,0.4)]">
            Start Search
          </Link>
        </div>
      </header>

      {/* Hero Section */}
      <section className="w-full max-w-4xl text-center mb-16 mt-8">
        <h2 className="text-5xl md:text-6xl font-extrabold tracking-tight mb-6">
          The Ultimate <span className="text-brand">AI Agent</span> Job Platform
        </h2>
        <p className="text-lg text-gray-300 max-w-2xl mx-auto">
          Let our specialized AI agents search, score, optimize, and apply for your dream jobs while you sleep.
        </p>
      </section>

      {/* Agents Dashboard Grid */}
      <section className="w-full max-w-6xl grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        
        {/* Agent Card 1 */}
        <div className="glass-panel glass-panel-hover p-6 rounded-2xl flex flex-col gap-4">
          <div className="w-12 h-12 rounded-full bg-brand/20 flex items-center justify-center border border-brand/50">
            <svg className="w-6 h-6 text-brand" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>
          </div>
          <h3 className="text-xl font-semibold">Job Search Agent</h3>
          <p className="text-sm text-gray-400">Scrapes the web continuously based on your precise role, location, and salary requirements.</p>
        </div>

        {/* Agent Card 2 */}
        <div className="glass-panel glass-panel-hover p-6 rounded-2xl flex flex-col gap-4">
          <div className="w-12 h-12 rounded-full bg-purple-500/20 flex items-center justify-center border border-purple-500/50">
            <svg className="w-6 h-6 text-purple-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
          </div>
          <h3 className="text-xl font-semibold">ATS Scoring Agent</h3>
          <p className="text-sm text-gray-400">Instantly compares your uploaded resume against the Job Description to calculate your match score.</p>
        </div>

        {/* Agent Card 3 */}
        <div className="glass-panel glass-panel-hover p-6 rounded-2xl flex flex-col gap-4">
          <div className="w-12 h-12 rounded-full bg-success/20 flex items-center justify-center border border-success/50">
            <svg className="w-6 h-6 text-success" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
            </svg>
          </div>
          <h3 className="text-xl font-semibold">ATS Improvement Agent</h3>
          <p className="text-sm text-gray-400">Suggests targeted edits to boost your score. Approve changes to generate a downloadable PDF.</p>
        </div>

      </section>

      {/* Footer */}
      <footer className="mt-auto pt-16 pb-8 text-center text-sm text-gray-500">
        <p>Powered by LangGraph and FastAPI • Deployed with Next.js</p>
      </footer>
    </main>
  );
}
