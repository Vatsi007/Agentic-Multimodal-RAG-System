import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import IngestPanel from './components/IngestPanel';
import ChatInterface from './components/ChatInterface';

export default function App() {
  const [sessionId, setSessionId] = useState(null);
  const [activeSources, setActiveSources] = useState([]);
  const [apiStatus, setApiStatus] = useState('checking'); // 'online' | 'offline' | 'checking'
  const [isIngesting, setIsIngesting] = useState(false);

  // Ping backend API health check on load and periodically
  const checkApiHealth = async () => {
    try {
      const res = await fetch('http://localhost:8000/', { method: 'GET' });
      if (res.ok) {
        setApiStatus('online');
      } else {
        setApiStatus('offline');
      }
    } catch {
      setApiStatus('offline');
    }
  };

  useEffect(() => {
    checkApiHealth();
    const interval = setInterval(checkApiHealth, 10000);
    return () => clearInterval(interval);
  }, []);

  const handleIngestSuccess = (newSessionId, source, type) => {
    setSessionId(newSessionId);
    setActiveSources((prev) => [
      ...prev,
      { source, type, timestamp: new Date() }
    ]);
  };

  const handleNewSession = () => {
    setSessionId(null);
    setActiveSources([]);
  };

  return (
    <div className="min-h-screen bg-[#090D16] text-slate-100 font-sans flex flex-col antialiased selection:bg-violet-500 selection:text-white relative overflow-x-hidden">
      {/* Background Radial Glow Decorations */}
      <div className="fixed top-0 left-1/4 w-[600px] h-[600px] bg-violet-600/10 rounded-full blur-[140px] pointer-events-none animate-pulse-glow" />
      <div className="fixed bottom-0 right-1/4 w-[600px] h-[600px] bg-cyan-600/10 rounded-full blur-[140px] pointer-events-none animate-pulse-glow" />

      {/* Navigation Header */}
      <Navbar
        sessionId={sessionId}
        onNewSession={handleNewSession}
        apiStatus={apiStatus}
      />

      {/* Main Studio Body */}
      <main className="flex-1 max-w-7xl w-full mx-auto p-4 sm:p-6 flex flex-col lg:flex-row gap-6 relative z-10">
        {/* Left Side: Ingestion Panel */}
        <IngestPanel
          onIngestSuccess={handleIngestSuccess}
          activeSources={activeSources}
          sessionId={sessionId}
          isIngesting={isIngesting}
          setIsIngesting={setIsIngesting}
        />

        {/* Right Side: Chat & Answer Stream */}
        <ChatInterface
          sessionId={sessionId}
          isIngested={activeSources.length > 0}
        />
      </main>
    </div>
  );
}
