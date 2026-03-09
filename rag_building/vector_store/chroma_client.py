from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from rag_building.config_settings.settings import *

def get_chroma_client(collection_name: str):
    embedder = OpenAIEmbeddings(
        model=EMBEDDING_MODEL,
        api_key=OPENROUTER_API_KEY,
        base_url=OPENROUTER_BASE_URL
    )

    return Chroma(
        collection_name=collection_name,
        persist_directory=CHROMA_PERSIST_DIR,  # SAME DIRECTORY
        embedding_function=embedder
    )

