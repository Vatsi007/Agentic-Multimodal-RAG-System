def is_conversational(query: str) -> bool:
    conversational_keywords = [
        "this", "that", "it", "they",
        "again", "more", "continue",
        "explain further", "what about",
        "summarize", "previous"
    ]

    query_lower = query.lower()
    return any(word in query_lower for word in conversational_keywords)
