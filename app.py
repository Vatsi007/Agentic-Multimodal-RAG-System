import os
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from rag_building.rag_pipeline import build_pipeline
from session import get_session

app = FastAPI(title="Multimodal RAG API")

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

pipelines = {}
session_metadata = {}

class IngestRequest(BaseModel):
    source: str
    session_id: str | None = None

class ChatRequest(BaseModel):
    query: str
    session_id: str

@app.get("/")
async def root():
    return {
        "status": "online",
        "message": "Welcome to the Multimodal RAG API. Use /ingest to add sources and /chat to ask questions."
    }

@app.get("/session/{session_id}")
async def get_session_info(session_id: str):
    if session_id in pipelines:
        meta = session_metadata.get(session_id, {})
        return {"session_id": session_id, "active": True, "source": meta.get("source", "Unknown")}
    return {"session_id": session_id, "active": False, "source": None}

@app.post("/ingest")
async def ingest(
    source: str = Form(None),
    session_id: str = Form(None),
    body: IngestRequest = Body(None)
):
    src = source if source else (body.source if body else None)
    sid = session_id if session_id else (body.session_id if body else None)

    if not src:
        raise HTTPException(status_code=400, detail="Source URL or path is required")

    sid, _ = get_session(sid)

    try:
        rag_chain, hyde, memory = build_pipeline(src)
        pipelines[sid] = {
            "rag_chain": rag_chain,
            "retriever": hyde,
            "memory": memory
        }
        session_metadata[sid] = {"source": src}
        return {
            "message": "Source ingested successfully",
            "session_id": sid,
            "source": src
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")

@app.post("/ingest-file")
async def ingest_file(
    file: UploadFile = File(...),
    session_id: str = Form(None)
):
    sid, _ = get_session(session_id)
    
    upload_dir = os.path.join(os.getcwd(), "uploads")
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, file.filename)
    
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    try:
        rag_chain, hyde, memory = build_pipeline(file_path)
        pipelines[sid] = {
            "rag_chain": rag_chain,
            "retriever": hyde,
            "memory": memory
        }
        session_metadata[sid] = {"source": file.filename, "file_path": file_path}
        return {
            "message": f"File '{file.filename}' uploaded and ingested successfully",
            "session_id": sid,
            "source": file.filename
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File ingestion failed: {str(e)}")

@app.post("/chat")
async def chat(
    query: str = Form(None),
    session_id: str = Form(None),
    body: ChatRequest = Body(None)
):
    q = query if query else (body.query if body else None)
    sid = session_id if session_id else (body.session_id if body else None)

    if not q or not sid:
        raise HTTPException(status_code=400, detail="Both 'query' and 'session_id' are required")

    session = pipelines.get(sid)
    if not session:
        raise HTTPException(status_code=404, detail="Invalid or expired session_id. Please ingest a document first.")

    rag_chain = session["rag_chain"]

    def token_stream():
        try:
            for chunk in rag_chain.stream(q):
                if isinstance(chunk, str):
                    yield chunk
                elif hasattr(chunk, "content") and chunk.content:
                    yield chunk.content
        except Exception as e:
            yield f"\n[Error generating response: {str(e)}]"

    return StreamingResponse(
        token_stream(),
        media_type="text/plain"
    )
