import uuid
from langchain_text_splitters import RecursiveCharacterTextSplitter

def parent_child_chunk(docs):
    # Ensure docs is a list and not empty
    if not docs:
        return [], []

    parent_splitter = RecursiveCharacterTextSplitter(chunk_size=1500, chunk_overlap=0)
    child_splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=50)

    # 1. Create Parent Chunks
    parents = parent_splitter.split_documents(docs)
    
    final_children = []
    
    # 2. For each parent, create children and link them via a unique ID
    for parent in parents:
        parent_id = str(uuid.uuid4())
        parent.metadata["doc_id"] = parent_id # Unique ID for this specific 1500char block
        
        # Create children ONLY from this specific parent
        children = child_splitter.split_documents([parent])
        
        for child in children:
            child.metadata["parent_id"] = parent_id # Link child to parent
            final_children.append(child)

    return parents, final_children
