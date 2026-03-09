from fastapi import FastAPI, UploadFile, Form
from fastapi.responses import StreamingResponse
from rag_building.rag_pipeline import build_pipeline
from session import get_session


app = FastAPI(title="Multimodal RAG API")

pipelines = {}

@app.get("/")
async def root():
    return {"message": "Welcome to the Multimodal RAG API. Use /ingest to add sources and /chat to ask questions."}

@app.post("/ingest")
async def ingest(
    source: str = Form(...),
    session_id: str | None = None
    ):
    # Get or create session
    session_id, _ = get_session(session_id)

    # Build RAG pipeline
    rag_chain, hyde, memory = build_pipeline(source)

    # Store everything for this session
    pipelines[session_id] = {
        "rag_chain": rag_chain,
        "retriever": hyde,
        "memory": memory
    }

    return {
        "message": "Source ingested successfully",
        "session_id": session_id
    }


@app.post("/chat")
async def chat(
    query: str = Form(...),
    session_id: str = Form(...)
    ):
    # Fetch session pipeline
    session = pipelines.get(session_id)

    if not session:
        return {"error": "Invalid session_id. Please ingest first."}

    rag_chain = session["rag_chain"]

    def token_stream():
        for chunk in rag_chain.stream(query):
            if isinstance(chunk, str):
                yield chunk
            elif hasattr(chunk, "content") and chunk.content:
                yield chunk.content

    return StreamingResponse(
        token_stream(),
        media_type="text/plain"
    )
