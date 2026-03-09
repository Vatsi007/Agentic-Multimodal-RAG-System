from langchain_openai import OpenAIEmbeddings
from rag_building.config_settings.settings import *

def get_embedder():
    return OpenAIEmbeddings(
        model=EMBEDDING_MODEL,
        api_key=OPENROUTER_API_KEY,
        base_url=OPENROUTER_BASE_URL
    )
