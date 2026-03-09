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
from langchain_community.document_compressors import FlashrankRerank
from flashrank import Ranker
import rag_building.rag.memory
import shutil, os
from rag_building.utils.dob import extract_dob,calculate_age

# ------------------ Setup ------------------

embedder = get_embedder()
my_reranker = FlashrankRerank(client=Ranker())
memory = rag_building.rag.memory.get_memory()

# ------------------ Input ------------------

user_input = input("Enter YouTube URL / PDF path / Web URL: ")

docs = load_user_input(user_input)
if docs is not None:
    print(f"✅ Loaded {len(docs)} documents.")
else:
    print("❌ Failed to load documents.")

docs = clean_documents(docs)
if not docs:
    raise ValueError("❌ All documents removed during cleaning.")

# ------------------ Chunking ------------------

is_youtube = any(
    "youtube" in str(doc.metadata.get("source", "")).lower()
    for doc in docs
)

if is_youtube:
    print("🟡 YouTube detected → timestamp window chunking")

    print("DEBUG raw transcript lines:", len(docs))
    final_children = merge_timestamp_chunks(docs, window_seconds=60)
    print("DEBUG merged chunks:", len(final_children))

else:
    parents, final_children = parent_child_chunk(docs)

if not final_children:
    raise ValueError("❌ No valid chunks after chunking.")

# ------------------ Reset Vector DB ------------------

if os.path.exists("./chroma_db"):
    shutil.rmtree("./chroma_db")

# ------------------ Retrieval ------------------

vectorstore = create_chroma(final_children, embedder)
hybrid = build_hybrid(final_children, vectorstore)
hyde = build_hyde(hybrid)

query = "Finally Who won the prize and what were the key moments?"
retrieved_docs = hyde.get_relevant_documents(query)

print("\n🔎 RETRIEVED CHUNKS:\n")
for i, doc in enumerate(retrieved_docs, 1):
    print(f"\n--- Chunk {i} ---")
    print(doc.page_content[:300])
    print(doc.metadata)

print("\n🧠 FINAL RAG ANSWER:\n")

rag_chain = build_rag_chain(hyde,my_reranker,RAG_PROMPT,memory)

print("\n✅ RAG system is ready!")
print("Type your questions below. Type 'exit' to quit.\n")

while True:
    user_question = input("\n❓ Your question: ").strip()

    if user_question.lower() in ["exit", "quit", "q"]:
        print("\n👋 Session ended. Goodbye!")
        break

    # ---------------- Factoid shortcut ----------------
    factoid_keywords = ["age", "dob", "date of birth", "full name", "born"]

    if any(k in user_question.lower() for k in factoid_keywords):
        printed = False
        retrieved = hyde.get_relevant_documents(user_question)

        for doc in retrieved:
            text = doc.page_content

            # 🔢 AGE handling (special case)
            if "age" in user_question.lower():
                for doc in retrieved:
                    # Prefer lead paragraph
                    if doc.metadata.get("section") == "lead":
                        dob = extract_dob(doc.page_content)
                        if dob:
                            age = calculate_age(*dob)
                            print(f"\n🧠 Answer:\n {age} years old.")
                            print("\n\n💬 Do you have another question?")
                            continue_outer = True
                            break
                    else:
                        print("\n🧠 Answer:\nAge is not explicitly available in the provided context.")
                        print("\n\n💬 Do you have another question?")
                        continue

            if doc.metadata.get("section") == "lead":
                print("\n🧠 Answer (from Wikipedia lead):\n")
                print(doc.page_content)
                printed = True
                break

        if not printed:
            for doc in retrieved:
                text = doc.page_content.lower()

                # Skip Wikipedia footer / license / meta junk
                if any(bad in text for bad in [
                    "last edited",
                    "creative commons",
                    "wikidata",
                    "categories",
                    "this page was",
                    "articles containing",
                    "pages using",
                ]):
                    continue

                print("\n🧠 Answer (from retrieved biography context):\n")
                print(doc.page_content)
                printed = True
                break

    # ---------------- Normal RAG ----------------
    else:
        print("\n🧠 Answer:\n")
        for chunk in rag_chain.stream(user_question):
            if isinstance(chunk, str):
                print(chunk, end="", flush=True)
            elif hasattr(chunk, "content") and chunk.content:
                print(chunk.content, end="", flush=True)

    # ---------------- Single prompt ----------------
    print("\n\n💬 Do you have another question?")
