import React, { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, Trash2, Copy, Check, Sparkles, AlertTriangle, ArrowDown, HelpCircle, Terminal } from 'lucide-react';

export default function ChatInterface({ sessionId, isIngested }) {
  const [messages, setMessages] = useState([]);
  const [inputQuery, setInputQuery] = useState('');
  const [isStreaming, setIsStreaming] = useState(false);
  const [copiedIndex, setCopiedIndex] = useState(null);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isStreaming]);

  const handleSend = async (queryText) => {
    const textToSend = queryText || inputQuery;
    if (!textToSend.trim() || isStreaming) return;

    if (!sessionId) {
      alert('Please ingest a source first to initialize your RAG session!');
      return;
    }

    const userMsg = { sender: 'user', text: textToSend.trim(), timestamp: new Date() };
    const botMsg = { sender: 'bot', text: '', isStreaming: true, timestamp: new Date() };

    setMessages((prev) => [...prev, userMsg, botMsg]);
    setInputQuery('');
    setIsStreaming(true);

    try {
      const formData = new FormData();
      formData.append('query', textToSend.trim());
      formData.append('session_id', sessionId);

      const response = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || 'Failed to fetch answer');
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let accumulatedText = '';

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value, { stream: true });
        accumulatedText += chunk;

        setMessages((prev) => {
          const updated = [...prev];
          const lastMsg = updated[updated.length - 1];
          if (lastMsg && lastMsg.sender === 'bot') {
            lastMsg.text = accumulatedText;
          }
          return updated;
        });
      }

      // Mark streaming done
      setMessages((prev) => {
        const updated = [...prev];
        const lastMsg = updated[updated.length - 1];
        if (lastMsg && lastMsg.sender === 'bot') {
          lastMsg.isStreaming = false;
        }
        return updated;
      });
    } catch (err) {
      setMessages((prev) => {
        const updated = [...prev];
        const lastMsg = updated[updated.length - 1];
        if (lastMsg && lastMsg.sender === 'bot') {
          lastMsg.text = `⚠️ Error: ${err.message || 'Server error'}. Please verify the source is ingested correctly.`;
          lastMsg.isStreaming = false;
          lastMsg.isError = true;
        }
        return updated;
      });
    } finally {
      setIsStreaming(false);
    }
  };

  const handleCopy = (text, index) => {
    navigator.clipboard.writeText(text);
    setCopiedIndex(index);
    setTimeout(() => setCopiedIndex(null), 2000);
  };

  const samplePrompts = [
    { title: "Key Summary", prompt: "Give me a high-level summary of the key points in this source." },
    { title: "Extract Q&A", prompt: "What are the main questions answered in this document?" },
    { title: "Deep Analysis", prompt: "Identify the critical conclusions and evidence provided." }
  ];

  return (
    <div className="flex-1 flex flex-col glass-card rounded-2xl border border-slate-800/80 shadow-2xl overflow-hidden h-[calc(100vh-140px)] min-h-[580px]">
      {/* Chat Top Header Bar */}
      <div className="px-6 py-3.5 border-b border-slate-800/80 bg-slate-950/40 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <div className="w-2.5 h-2.5 rounded-full bg-cyan-400 animate-ping" />
          <span className="text-xs font-semibold text-slate-200">Interactive RAG Stream</span>
        </div>

        {messages.length > 0 && (
          <button
            onClick={() => setMessages([])}
            className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-slate-800/60 hover:bg-slate-700/80 text-[11px] text-slate-400 hover:text-slate-200 transition-all border border-slate-700/50"
          >
            <Trash2 className="w-3.5 h-3.5 text-slate-400" />
            <span>Clear Chat</span>
          </button>
        )}
      </div>

      {/* Message Feed Area */}
      <div className="flex-1 overflow-y-auto p-6 space-y-6">
        {messages.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-center p-6 my-auto">
            <div className="w-16 h-16 rounded-2xl bg-gradient-to-tr from-violet-600/30 via-indigo-600/30 to-cyan-500/30 border border-violet-500/30 flex items-center justify-center mb-4 shadow-xl glow-purple">
              <Bot className="w-8 h-8 text-cyan-400 animate-pulse" />
            </div>
            <h3 className="text-xl font-bold text-white mb-2">Multimodal RAG Assistant Ready</h3>
            <p className="text-xs text-slate-400 max-w-md mb-8">
              {isIngested
                ? "Your knowledge base is active! Ask any question about your ingested document or video below."
                : "Ingest a YouTube link, PDF document, or Web URL on the left to start asking intelligent contextual questions."}
            </p>

            {/* Quick Prompt Cards */}
            {isIngested && (
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 w-full max-w-xl">
                {samplePrompts.map((card, idx) => (
                  <button
                    key={idx}
                    onClick={() => handleSend(card.prompt)}
                    className="p-3.5 rounded-xl bg-slate-900/60 hover:bg-slate-800/80 border border-slate-800 hover:border-violet-500/50 text-left transition-all group"
                  >
                    <p className="text-xs font-semibold text-slate-200 group-hover:text-violet-300 flex items-center justify-between mb-1">
                      <span>{card.title}</span>
                      <Sparkles className="w-3 h-3 text-slate-500 group-hover:text-violet-400" />
                    </p>
                    <p className="text-[11px] text-slate-400 line-clamp-2">{card.prompt}</p>
                  </button>
                ))}
              </div>
            )}
          </div>
        ) : (
          messages.map((msg, index) => (
            <div
              key={index}
              className={`flex gap-3 max-w-3xl ${msg.sender === 'user' ? 'ml-auto flex-row-reverse' : ''}`}
            >
              {/* Avatar */}
              <div className={`w-8 h-8 rounded-xl flex items-center justify-center flex-shrink-0 text-white shadow-md ${
                msg.sender === 'user'
                  ? 'bg-gradient-to-r from-violet-600 to-indigo-600'
                  : 'bg-slate-900 border border-slate-700/80 text-cyan-400'
              }`}>
                {msg.sender === 'user' ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4 text-cyan-400" />}
              </div>

              {/* Message Bubble */}
              <div className={`group relative p-4 rounded-2xl text-xs leading-relaxed max-w-[85%] ${
                msg.sender === 'user'
                  ? 'bg-gradient-to-r from-violet-600 via-indigo-600 to-slate-900 text-white shadow-lg shadow-indigo-950/40 rounded-tr-none'
                  : msg.isError
                  ? 'bg-rose-950/40 border border-rose-800/80 text-rose-200 rounded-tl-none'
                  : 'glass-card border border-slate-800/90 text-slate-200 shadow-xl rounded-tl-none'
              }`}>
                {/* Content */}
                <div className="whitespace-pre-wrap font-sans">
                  {msg.text || (msg.isStreaming && (
                    <span className="flex items-center gap-1 text-slate-400 italic">
                      <span className="w-1.5 h-1.5 rounded-full bg-cyan-400 animate-ping" />
                      Retrieving context & generating answer...
                    </span>
                  ))}
                </div>

                {/* Actions Bar for Bot Messages */}
                {msg.sender === 'bot' && msg.text && !msg.isStreaming && (
                  <div className="mt-3 pt-2 border-t border-slate-800/80 flex items-center justify-between text-[10px] text-slate-400">
                    <span className="flex items-center gap-1 text-slate-400">
                      <Terminal className="w-3 h-3 text-cyan-400" />
                      RAG Context Verified
                    </span>
                    <button
                      onClick={() => handleCopy(msg.text, index)}
                      className="flex items-center gap-1 hover:text-white transition-colors p-1 rounded hover:bg-slate-800"
                    >
                      {copiedIndex === index ? (
                        <>
                          <Check className="w-3 h-3 text-emerald-400" />
                          <span className="text-emerald-400">Copied</span>
                        </>
                      ) : (
                        <>
                          <Copy className="w-3 h-3 text-slate-400" />
                          <span>Copy</span>
                        </>
                      )}
                    </button>
                  </div>
                )}
              </div>
            </div>
          ))
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Chat Input Bar */}
      <div className="p-4 bg-slate-950/60 border-t border-slate-800/80">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleSend();
          }}
          className="relative flex items-center"
        >
          <input
            type="text"
            value={inputQuery}
            onChange={(e) => setInputQuery(e.target.value)}
            disabled={isStreaming || !isIngested}
            placeholder={
              !isIngested
                ? "Ingest a document or video on the left to start asking questions..."
                : "Ask a question about your ingested knowledge base..."
            }
            className="w-full glass-input rounded-xl pl-4 pr-12 py-3 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500/80 disabled:opacity-50 transition-all shadow-inner"
          />

          <button
            type="submit"
            disabled={isStreaming || !inputQuery.trim() || !isIngested}
            className="absolute right-2 p-2 rounded-lg bg-gradient-to-r from-violet-600 to-cyan-600 hover:from-violet-500 hover:to-cyan-500 text-white shadow-md disabled:opacity-40 disabled:cursor-not-allowed transition-all"
          >
            <Send className="w-3.5 h-3.5" />
          </button>
        </form>
        <div className="flex items-center justify-between mt-2 px-1 text-[10px] text-slate-400">
          <span>Press <kbd className="px-1 py-0.5 rounded bg-slate-800 border border-slate-700 text-slate-300 font-mono">Enter</kbd> to submit</span>
          <span>FastAPI + Chromadb Vector Backend</span>
        </div>
      </div>
    </div>
  );
}
