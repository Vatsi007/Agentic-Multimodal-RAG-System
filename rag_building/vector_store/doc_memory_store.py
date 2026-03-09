from vector_store.chroma_client import get_chroma_client

def get_document_store():
    return get_chroma_client(collection_name="documents")


from vector_store.chroma_client import get_chroma_client

def get_memory_store():
    return get_chroma_client(collection_name="memory")
