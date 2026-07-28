# 🧠 Multimodal RAG Studio

An enterprise-grade, high-performance **Multimodal Retrieval-Augmented Generation (RAG)** platform. This system seamlessly ingests **YouTube Videos**, **PDF/Text Documents**, and **Web Pages**, indexes them into a vector store, and provides a real-time streaming AI chat interface powered by **HYDE (Hypothetical Document Embeddings)** and **FlashRank Reranking**.

---

## ✨ Features at a Glance

### 🚀 **Advanced RAG Pipeline Stack**
- **Unified Multi-Source Ingestion**: Ingest YouTube video transcripts with timestamp merging, local PDF/document files, and arbitrary web URLs.
- **Parent-Child Chunking & Preprocessing**: Smart document cleaning and hierarchical chunking to maintain macro context with micro precision.
- **HYDE + Hybrid Retrieval**: Combines Hypothetical Document Embeddings (HYDE) with BM25 keyword search and vector similarity.
- **FlashRank Re-ranking**: Secondary neural compressor re-ranking to boost top-\(K\) chunk precision before LLM generation.
- **ChromaDB Vector Store**: Local persistent vector database storing high-dimensional embedding vectors.

### 🎨 **State-of-the-Art Frontend**
- **Obsidian Glassmorphism Theme**: Built with **React 19**, **Vite**, and **Tailwind CSS**.
- **Real-Time Token Streaming**: Real-time SSE / token streaming response with live typewriter animation.
- **Backend Monitor**: Dynamic API health check indicator and session manager with 1-click Session ID copying.
- **Drag-and-Drop Ingestion Hub**: Tabbed ingestion workspace with celebratory confetti feedback on vector indexing.
- **Interactive Chat Interface**: Quick-prompt suggestion cards, markdown support, auto-scroll, and 1-click copy answer functionality.

---

## 🏗️ Architecture Overview

```mermaid
graph TD
    A[User Input: YouTube / PDF / Web URL] --> B[Unified Data Loaders]
    B --> C[Document Cleaning & Parent-Child Chunking]
    C --> D[Embedder & ChromaDB Vector Store]
    D --> E[Hybrid Search + HYDE Retriever]
    E --> F[FlashRank Re-ranker]
    F --> G[LangChain RAG Chain]
    G --> H[FastAPI Token Stream Endpoint /chat]
    H --> I[React + Tailwind Glassmorphism UI]
```

---

## 📁 Repository Structure

```
d:/PROJECTS/RAG FULL/
├── app.py                     # FastAPI server handling CORS, ingestion, file uploads & chat streaming
├── session.py                 # Multi-session state management
├── mains.py                   # CLI entrypoint for testing core pipeline
├── requirements.txt           # Python dependencies for the RAG backend
├── rag_building/              # Core RAG Architecture
│   ├── chunking/              # Parent-child chunking strategy
│   ├── embedding/            # Embedding models setup
│   ├── loaders/              # YouTube, PDF, and Web document loaders
│   ├── preprocessing/        # Text cleaning and normalization
│   ├── rag/                  # RAG prompt, memory, and chain definition
│   ├── retriever/            # Hybrid search and HYDE implementation
│   ├── vector_store/         # ChromaDB creation & maintenance
│   └── rag_pipeline.py       # Main pipeline orchestrator
└── frontend/                  # Modern React + Tailwind CSS Web Application
    ├── src/
    │   ├── components/
    │   │   ├── Navbar.jsx        # Top bar with API health status & session tools
    │   │   ├── IngestPanel.jsx   # Multi-tab ingestion hub (YouTube, PDF, Web)
    │   │   └── ChatInterface.jsx # Real-time streaming chat window
    │   ├── App.jsx               # Main application container & state manager
    │   └── index.css             # Glassmorphism design tokens & Tailwind v4 setup
    └── package.json
```

---

## ⚡ Quickstart Guide

### Prerequisites
- **Python 3.10+**
- **Node.js v18+** & **npm**

---

### 1. Backend Setup (FastAPI)

1. **Activate your Python environment** (e.g. `RagFull`):
   ```bash
   # Ensure dependencies are installed
   pip install -r requirements.txt
   ```

2. **Configure Environment Variables**:
   Create a `.env` file in the root directory and add your API keys:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   ```

3. **Launch the FastAPI Server**:
   ```bash
   uvicorn app:app --reload --port 8000
   ```
   The backend API will run on `http://localhost:8000`.

---

### 2. Frontend Setup (React + Vite)

1. **Navigate to the frontend folder**:
   ```bash
   cd frontend
   ```

2. **Install Dependencies**:
   ```bash
   npm install
   ```

3. **Start Development Server**:
   ```bash
   npm run dev
   ```

4. **Access Studio**:
   Open **`http://localhost:5173`** in your browser.

---

## 📡 API Endpoint Reference

| Method | Endpoint | Description | Payload / Query |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | API status check | None |
| `GET` | `/session/{session_id}` | Retrieve session active state & source metadata | `session_id` |
| `POST` | `/ingest` | Ingest YouTube video URL, Web URL, or raw document path | `source` (Form/JSON), `session_id` |
| `POST` | `/ingest-file` | Upload & index local PDF/TXT file | `file` (UploadFile), `session_id` |
| `POST` | `/chat` | Stream answer tokens generated from active vector context | `query`, `session_id` |

---

## 🛡️ License & Acknowledgments
**Srivathsan S**

**B.Tech Artificial Intelligence & Data Science**


Built using **LangChain**, **FastAPI**, **ChromaDB**, **React**, and **Tailwind CSS**.
