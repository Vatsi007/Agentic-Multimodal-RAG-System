from langchain_community.vectorstores import Chroma
from rag_building.config_settings.settings import *


def create_chroma(docs, embedder):
    return Chroma.from_documents(
        documents=docs,
        embedding=embedder,
        persist_directory=CHROMA_PERSIST_DIR
    )

def load_chroma(embedder):
    return Chroma(
        persist_directory=CHROMA_PERSIST_DIR,
        embedding_function=embedder
    )
