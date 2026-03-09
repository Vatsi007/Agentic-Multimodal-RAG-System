from rag_building.rag_pipeline import build_pipeline


print("🚀 RAG System Initializing...\n")

user_input = input("Enter YouTube URL / PDF path / Web URL: ").strip()

rag_chain, retriever, memory = build_pipeline(user_input)

print("\n✅ RAG system is ready!")
print("Type your questions below. Type 'exit' to quit.\n")

while True:
    user_question = input("\n❓ Your question: ").strip()

    if user_question.lower() in ["exit", "quit", "q"]:
        print("\n👋 Session ended. Goodbye!")
        break

    print("\n🧠 Answer:\n")

    for chunk in rag_chain.stream(user_question):
        if isinstance(chunk, str):
            print(chunk, end="", flush=True)
        elif hasattr(chunk, "content") and chunk.content:
            print(chunk.content, end="", flush=True)

    print("\n\n💬 Do you have another question?")

