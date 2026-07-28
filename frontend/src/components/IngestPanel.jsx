import React, { useState } from 'react';
import { Video, FileText, Globe, UploadCloud, Loader2, CheckCircle2, AlertCircle, ArrowRight, Database, Sparkles, Layers } from 'lucide-react';
import confetti from 'canvas-confetti';

export default function IngestPanel({ onIngestSuccess, activeSources, sessionId, isIngesting, setIsIngesting }) {
  const [activeTab, setActiveTab] = useState('youtube'); // 'youtube' | 'pdf' | 'web'
  const [urlInput, setUrlInput] = useState('');
  const [selectedFile, setSelectedFile] = useState(null);
  const [statusMessage, setStatusMessage] = useState(null); // { type: 'success'|'error', text: '' }

  const handleUrlSubmit = async (e) => {
    e.preventDefault();
    if (!urlInput.trim()) return;

    setIsIngesting(true);
    setStatusMessage(null);

    const formData = new FormData();
    formData.append('source', urlInput.trim());
    if (sessionId) formData.append('session_id', sessionId);

    try {
      const response = await fetch('http://localhost:8000/ingest', {
        method: 'POST',
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Failed to ingest source');
      }

      setStatusMessage({ type: 'success', text: 'Source ingested & knowledge base ready!' });
      confetti({ particleCount: 50, spread: 60, origin: { y: 0.8 } });
      onIngestSuccess(data.session_id, data.source, activeTab);
      setUrlInput('');
    } catch (err) {
      setStatusMessage({ type: 'error', text: err.message || 'Error ingesting source' });
    } finally {
      setIsIngesting(false);
    }
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files?.[0] || selectedFile;
    if (!file) return;

    setIsIngesting(true);
    setStatusMessage(null);

    const formData = new FormData();
    formData.append('file', file);
    if (sessionId) formData.append('session_id', sessionId);

    try {
      const response = await fetch('http://localhost:8000/ingest-file', {
        method: 'POST',
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'File upload & ingestion failed');
      }

      setStatusMessage({ type: 'success', text: `File "${file.name}" ingested successfully!` });
      confetti({ particleCount: 60, spread: 70, origin: { y: 0.8 } });
      onIngestSuccess(data.session_id, data.source, 'pdf');
      setSelectedFile(null);
    } catch (err) {
      setStatusMessage({ type: 'error', text: err.message || 'Error uploading file' });
    } finally {
      setIsIngesting(false);
    }
  };

  return (
    <div className="w-full lg:w-[420px] flex-shrink-0 flex flex-col gap-6">
      {/* Ingestion Box */}
      <div className="glass-card rounded-2xl p-6 border border-slate-800/80 shadow-2xl relative overflow-hidden">
        {/* Ambient Gradient Glow */}
        <div className="absolute -top-24 -left-24 w-48 h-48 bg-violet-600/20 rounded-full blur-3xl pointer-events-none" />
        <div className="absolute -bottom-24 -right-24 w-48 h-48 bg-cyan-600/20 rounded-full blur-3xl pointer-events-none" />

        <div className="flex items-center gap-2 mb-4">
          <Database className="w-5 h-5 text-violet-400" />
          <h2 className="text-lg font-semibold text-white">Ingest Knowledge Base</h2>
        </div>
        <p className="text-xs text-slate-400 mb-5">
          Provide a YouTube link, PDF document, or Web URL to vectorize and index into Chromadb.
        </p>

        {/* Tab Selection */}
        <div className="grid grid-cols-3 gap-1.5 p-1 bg-slate-950/60 rounded-xl border border-slate-800/80 mb-5">
          <button
            onClick={() => { setActiveTab('youtube'); setStatusMessage(null); }}
            className={`flex items-center justify-center gap-1.5 py-2 px-3 rounded-lg text-xs font-medium transition-all ${
              activeTab === 'youtube'
                ? 'bg-gradient-to-r from-red-600 to-rose-600 text-white shadow-md shadow-rose-950'
                : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/40'
            }`}
          >
            <Video className="w-3.5 h-3.5" />
            <span>YouTube</span>
          </button>

          <button
            onClick={() => { setActiveTab('pdf'); setStatusMessage(null); }}
            className={`flex items-center justify-center gap-1.5 py-2 px-3 rounded-lg text-xs font-medium transition-all ${
              activeTab === 'pdf'
                ? 'bg-gradient-to-r from-violet-600 to-indigo-600 text-white shadow-md shadow-indigo-950'
                : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/40'
            }`}
          >
            <FileText className="w-3.5 h-3.5" />
            <span>PDF File</span>
          </button>

          <button
            onClick={() => { setActiveTab('web'); setStatusMessage(null); }}
            className={`flex items-center justify-center gap-1.5 py-2 px-3 rounded-lg text-xs font-medium transition-all ${
              activeTab === 'web'
                ? 'bg-gradient-to-r from-cyan-600 to-blue-600 text-white shadow-md shadow-cyan-950'
                : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/40'
            }`}
          >
            <Globe className="w-3.5 h-3.5" />
            <span>Web URL</span>
          </button>
        </div>

        {/* Tab Contents */}
        {activeTab === 'youtube' && (
          <form onSubmit={handleUrlSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">YouTube Video URL</label>
              <input
                type="url"
                value={urlInput}
                onChange={(e) => setUrlInput(e.target.value)}
                placeholder="https://www.youtube.com/watch?v=..."
                required
                className="w-full glass-input rounded-xl px-3.5 py-2.5 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-violet-500/80 transition-all"
              />
            </div>

            <button
              type="submit"
              disabled={isIngesting || !urlInput.trim()}
              className="w-full py-2.5 px-4 rounded-xl bg-gradient-to-r from-rose-600 via-violet-600 to-indigo-600 hover:from-rose-500 hover:to-indigo-500 text-white text-xs font-semibold flex items-center justify-center gap-2 shadow-lg shadow-violet-950/50 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
            >
              {isIngesting ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin text-white" />
                  <span>Processing Video Transcript...</span>
                </>
              ) : (
                <>
                  <span>Ingest YouTube Video</span>
                  <ArrowRight className="w-4 h-4" />
                </>
              )}
            </button>
          </form>
        )}

        {activeTab === 'pdf' && (
          <div className="space-y-4">
            <label className="relative flex flex-col items-center justify-center w-full h-36 rounded-xl border-2 border-dashed border-slate-700/80 hover:border-violet-500/80 bg-slate-900/40 hover:bg-slate-900/80 cursor-pointer transition-all p-4 text-center group">
              <input
                type="file"
                accept=".pdf,.txt,.docx"
                onChange={handleFileUpload}
                disabled={isIngesting}
                className="hidden"
              />
              <UploadCloud className="w-8 h-8 text-violet-400 group-hover:scale-110 transition-transform mb-2" />
              <p className="text-xs text-slate-300 font-medium">
                Click to browse or drop your PDF / Doc here
              </p>
              <p className="text-[10px] text-slate-500 mt-1">Supports PDF, TXT up to 50MB</p>
            </label>

            {isIngesting && (
              <div className="flex items-center justify-center gap-2 py-2 text-xs text-violet-400 animate-pulse">
                <Loader2 className="w-4 h-4 animate-spin" />
                <span>Chunking & Vectorizing Document...</span>
              </div>
            )}
          </div>
        )}

        {activeTab === 'web' && (
          <form onSubmit={handleUrlSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">Web Article or Document Path</label>
              <input
                type="text"
                value={urlInput}
                onChange={(e) => setUrlInput(e.target.value)}
                placeholder="https://example.com/article OR C:\path\to\doc.pdf"
                required
                className="w-full glass-input rounded-xl px-3.5 py-2.5 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500/80 transition-all"
              />
            </div>

            <button
              type="submit"
              disabled={isIngesting || !urlInput.trim()}
              className="w-full py-2.5 px-4 rounded-xl bg-gradient-to-r from-cyan-600 via-indigo-600 to-violet-600 hover:from-cyan-500 hover:to-violet-500 text-white text-xs font-semibold flex items-center justify-center gap-2 shadow-lg shadow-cyan-950/50 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
            >
              {isIngesting ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin text-white" />
                  <span>Loading & Parsing Source...</span>
                </>
              ) : (
                <>
                  <span>Ingest Source</span>
                  <ArrowRight className="w-4 h-4" />
                </>
              )}
            </button>
          </form>
        )}

        {/* Feedback Message */}
        {statusMessage && (
          <div className={`mt-4 p-3 rounded-xl border flex items-start gap-2.5 text-xs ${
            statusMessage.type === 'success'
              ? 'bg-emerald-950/50 border-emerald-800/80 text-emerald-300'
              : 'bg-rose-950/50 border-rose-800/80 text-rose-300'
          }`}>
            {statusMessage.type === 'success' ? (
              <CheckCircle2 className="w-4 h-4 text-emerald-400 flex-shrink-0 mt-0.5" />
            ) : (
              <AlertCircle className="w-4 h-4 text-rose-400 flex-shrink-0 mt-0.5" />
            )}
            <span>{statusMessage.text}</span>
          </div>
        )}
      </div>

      {/* Active Knowledge Base Card */}
      <div className="glass-card rounded-2xl p-5 border border-slate-800/80 flex flex-col gap-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2 text-slate-200 font-semibold text-xs uppercase tracking-wider">
            <Layers className="w-4 h-4 text-cyan-400" />
            <span>Active Knowledge Base</span>
          </div>
          <span className="text-[10px] px-2 py-0.5 rounded-full bg-slate-800 text-slate-400">
            {activeSources.length} {activeSources.length === 1 ? 'source' : 'sources'}
          </span>
        </div>

        {activeSources.length === 0 ? (
          <div className="text-center py-6 border border-dashed border-slate-800 rounded-xl bg-slate-900/20">
            <Sparkles className="w-6 h-6 text-slate-600 mx-auto mb-2" />
            <p className="text-xs text-slate-400">No sources ingested in this session yet.</p>
            <p className="text-[10px] text-slate-500 mt-1">Ingest a link or file above to get started.</p>
          </div>
        ) : (
          <div className="space-y-2 max-h-48 overflow-y-auto pr-1">
            {activeSources.map((item, idx) => (
              <div key={idx} className="p-3 rounded-xl bg-slate-900/70 border border-slate-800 flex items-center gap-3">
                {item.type === 'youtube' && <Video className="w-4 h-4 text-rose-500 flex-shrink-0" />}
                {item.type === 'pdf' && <FileText className="w-4 h-4 text-violet-400 flex-shrink-0" />}
                {item.type === 'web' && <Globe className="w-4 h-4 text-cyan-400 flex-shrink-0" />}
                <div className="flex-1 min-w-0">
                  <p className="text-xs text-slate-200 font-medium truncate" title={item.source}>
                    {item.source}
                  </p>
                  <p className="text-[10px] text-slate-500">Indexed & Hybrid Reranked</p>
                </div>
                <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
