from typing import List, Dict, Any

from langchain_openai import ChatOpenAI
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda
from langchain.retrievers import ContextualCompressionRetriever

from rag_building.config_settings.settings import *
from rag_building.utils.query_classifier import is_conversational


# -----------------------------
# Helper: format docs WITH metadata
# -----------------------------
selector_llm = ChatOpenAI(
    model=LLM_MODEL,
    api_key=OPENROUTER_API_KEY,
    base_url=OPENROUTER_BASE_URL,
    temperature=0
)



def format_docs_with_metadata(docs: List[Document]) -> str:
    formatted_chunks = []

    for i, doc in enumerate(docs, 1):
        meta = doc.metadata or {}

        formatted_chunks.append(
            f"""
            [Chunk {i}]
            Title: {meta.get("title", "Unknown")}
            Author: {meta.get("author", "Unknown")}
            Timestamp: {meta.get("timestamp", "N/A")}
            Source: {meta.get("source", "N/A")}

            Content:
            {doc.page_content}
            """
        )

    return "\n\n".join(formatted_chunks)



# -----------------------------
# Main RAG Chain Builder
# -----------------------------

def build_rag_chain(retriever, compressor, prompt, memory):

    llm = ChatOpenAI(
        model=LLM_MODEL,
        api_key=OPENROUTER_API_KEY,
        base_url=OPENROUTER_BASE_URL,
        temperature=0,
        streaming=True
    )

    # ✅ Build runnable retriever ONCE
    runnable_retriever = RunnableLambda(
        lambda q: retriever.get_relevant_documents(q)
    )

    # ✅ Wrap with contextual compression ONCE
    compression_retriever = ContextualCompressionRetriever(
        base_compressor=compressor,
        base_retriever=runnable_retriever
    )

    # 🔑 Retrieve → rerank → return DOCUMENTS
    def retrieve_and_rerank_docs(query: str) -> List[Document]:
        return compression_retriever.invoke(query)

    # 🔑 Memory handling (Option-1 + Option-3)
    def get_chat_history(query: str) -> str:
        if is_conversational(query):
            return memory.load_memory_variables({}).get("chat_history", "")
        return ""
    
    # 🔹 Deterministic filtering (NON-LLM)
    def filter_chunks(docs: List[Document]) -> List[Document]:
        filtered = []
        for doc in docs:
            text = doc.page_content.lower()

            # Drop boilerplate
            if any(bad in text for bad in [
                "last edited",
                "creative commons",
                "wikidata",
                "categories",
                "articles containing",
                "pages using",
                "navigation menu",
                "external links",
            ]):
                continue

            filtered.append(doc)

        # Safety fallback
        if not filtered and docs:
            filtered = docs[:3]

        return filtered[:5]
   
     # 🔹 Prepare grounded context
    def prepare_context(x: Dict[str, Any]) -> Dict[str, Any]:
        docs = filter_chunks(x["docs"])
        return {
            "context": format_docs_with_metadata(docs),
            "question": x["question"],
            "chat_history": x["chat_history"],
        }


    return (
        {
            "docs": retrieve_and_rerank_docs,
            "question": lambda q: q,
            "chat_history": get_chat_history,
        }
        | RunnableLambda(prepare_context)
        | prompt
        | llm
        | StrOutputParser()
    )

