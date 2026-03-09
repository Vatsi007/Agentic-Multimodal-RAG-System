import os
import shutil
import time

from langchain.retrievers import ContextualCompressionRetriever
from langchain_core.runnables import RunnableLambda
from langchain_core.runnables import RunnableLambda
from rag_building.loaders.unified_loader import load_user_input
from rag_building.loaders.youtube_loader import merge_timestamp_chunks
from rag_building.preprocessing.preprocess import clean_documents
from rag_building.chunking.parent_child import parent_child_chunk
from rag_building.embedding.embedder import get_embedder
from rag_building.vector_store.chroma_store import create_chroma
from rag_building.retriever.hybrid import build_hybrid
from rag_building.retriever.hyde import build_hyde
from rag_building.rag.pipeline import build_rag_chain
from rag_building.rag.prompt import RAG_PROMPT
from rag_building.rag.memory import get_memory

from langchain_community.document_compressors import FlashrankRerank
from flashrank import Ranker


def build_pipeline(user_input: str):
    """
    Builds and returns a fully wired RAG pipeline.
    Returns:
        rag_chain, retriever, memory
    """

    # ------------------ Embeddings & memory ------------------
    embedder = get_embedder()
    memory = get_memory()

    # ------------------ Load documents ------------------
    docs = load_user_input(user_input)
    if not docs:
        raise ValueError("❌ Failed to load documents")

    docs = clean_documents(docs)
    if not docs:
        raise ValueError("❌ All documents removed during cleaning")

    # ------------------ Chunking ------------------
    is_youtube = any(
        "youtube" in str(doc.metadata.get("source", "")).lower()
        for doc in docs
    )

    if is_youtube:
        final_children = merge_timestamp_chunks(docs, window_seconds=60)
    else:
        _, final_children = parent_child_chunk(docs)

    if not final_children:
        raise ValueError("❌ No valid chunks after chunking")

    # ------------------ Reset Vector DB (fresh ingest) ------------------
    # if os.path.exists("./chroma_db"):
    #     shutil.rmtree("./chroma_db")
    def safe_delete(path: str):
        for _ in range(3):
            try:
                if os.path.exists(path):
                    shutil.rmtree(path)
                return
            except PermissionError:
                time.sleep(1)

        print(f"⚠️ Could not delete {path}. Please restart the process.")

    safe_delete("./chroma_db")


    # ------------------ Vector store ------------------
    vectorstore = create_chroma(final_children, embedder)

    # ------------------ Retrieval stack ------------------
    hybrid = build_hybrid(final_children, vectorstore)
    hyde = build_hyde(hybrid)

    query = "what are the projects he has done?"                    #       <--- TEST QUERY

    retrieved_docs = hyde.get_relevant_documents(query)

    print("\n🔎 RETRIEVED CHUNKS:\n")

    for i, doc in enumerate(retrieved_docs):
        print(f"\n--- Chunk {i+1} ---")
        print(doc.page_content)

    

    # ------------------ Reranker ------------------
    my_reranker = FlashrankRerank(
        client=Ranker(),
        top_n=5
    )

    compression_retriever = ContextualCompressionRetriever(
    base_compressor=my_reranker,
    base_retriever=RunnableLambda(lambda q: hyde.get_relevant_documents(q))
    )

    reranked_docs = compression_retriever.invoke(query)

    print("\n🔎 RERANKED CHUNKS:\n")

    for i, doc in enumerate(reranked_docs):
        print(f"\n--- Chunk {i+1} ---")
        print(doc.page_content)

    # ------------------ Final RAG chain ------------------
    rag_chain = build_rag_chain(
        hyde,
        my_reranker,
        RAG_PROMPT,
        memory
    )

    return rag_chain, hyde, memory
