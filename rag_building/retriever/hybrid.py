from langchain.retrievers import EnsembleRetriever
from langchain_community.retrievers import BM25Retriever

def build_hybrid(docs, vectorstore):
    sparse = BM25Retriever.from_documents(docs)
    dense = vectorstore.as_retriever()

    return EnsembleRetriever(
        retrievers=[dense, sparse],
        weights=[0.7, 0.3]
    )
