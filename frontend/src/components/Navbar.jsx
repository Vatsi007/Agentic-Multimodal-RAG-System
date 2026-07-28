import React, { useState, useEffect } from 'react';
import { Sparkles, Cpu, CheckCircle2, XCircle, RefreshCw, Copy, Check } from 'lucide-react';

export default function Navbar({ sessionId, onNewSession, apiStatus }) {
  const [copied, setCopied] = useState(false);

  const copySessionId = () => {
    if (!sessionId) return;
    navigator.clipboard.writeText(sessionId);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <header className="sticky top-0 z-50 glass-card border-b border-slate-800/80 px-6 py-4 flex items-center justify-between shadow-2xl">
      {/* Brand Header */}
      <div className="flex items-center gap-3">
        <div className="relative flex items-center justify-center w-10 h-10 rounded-xl bg-gradient-to-tr from-violet-600 via-indigo-600 to-cyan-400 p-[1px] shadow-lg shadow-indigo-500/20">
          <div className="w-full h-full bg-slate-950 rounded-xl flex items-center justify-center">
            <Sparkles className="w-5 h-5 text-cyan-400 animate-pulse" />
          </div>
        </div>
        <div>
          <h1 className="text-xl font-bold bg-gradient-to-r from-white via-slate-100 to-slate-400 bg-clip-text text-transparent flex items-center gap-2">
            Multimodal RAG <span className="text-xs px-2 py-0.5 rounded-full bg-violet-500/10 border border-violet-500/30 text-violet-400 font-mono">v2.0</span>
          </h1>
          <p className="text-xs text-slate-400">Hybrid Vector Retrieval & HYDE Engine</p>
        </div>
      </div>

      {/* Right Tools: Server Status & Session */}
      <div className="flex items-center gap-4">
        {/* Backend API Status Pill */}
        <div className={`flex items-center gap-2 px-3 py-1.5 rounded-full border text-xs font-medium backdrop-blur-md transition-all ${
          apiStatus === 'online' 
            ? 'bg-emerald-950/40 border-emerald-800/60 text-emerald-400 shadow-sm shadow-emerald-950'
            : apiStatus === 'checking'
            ? 'bg-amber-950/40 border-amber-800/60 text-amber-400'
            : 'bg-rose-950/40 border-rose-800/60 text-rose-400'
        }`}>
          {apiStatus === 'online' && <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />}
          {apiStatus === 'checking' && <RefreshCw className="w-3.5 h-3.5 text-amber-400 animate-spin" />}
          {apiStatus === 'offline' && <XCircle className="w-3.5 h-3.5 text-rose-400" />}
          <span>
            {apiStatus === 'online' ? 'FastAPI Connected' : apiStatus === 'checking' ? 'Checking Backend...' : 'Backend Offline'}
          </span>
        </div>

        {/* Session ID Pill */}
        {sessionId && (
          <div className="hidden sm:flex items-center gap-2 bg-slate-800/60 border border-slate-700/60 px-3 py-1.5 rounded-xl text-xs text-slate-300">
            <Cpu className="w-3.5 h-3.5 text-indigo-400" />
            <span className="font-mono text-slate-400 truncate max-w-[110px]" title={sessionId}>
              {sessionId.slice(0, 8)}...
            </span>
            <button
              onClick={copySessionId}
              className="text-slate-400 hover:text-white transition-colors p-1 rounded hover:bg-slate-700/50"
              title="Copy Session ID"
            >
              {copied ? <Check className="w-3 h-3 text-emerald-400" /> : <Copy className="w-3 h-3" />}
            </button>
          </div>
        )}

        {/* New Session Button */}
        <button
          onClick={onNewSession}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-800/80 hover:bg-slate-700/80 border border-slate-700 text-xs text-slate-200 font-medium transition-all hover:border-slate-600 shadow-sm"
        >
          <RefreshCw className="w-3.5 h-3.5 text-slate-400" />
          <span>New Session</span>
        </button>
      </div>
    </header>
  );
}
