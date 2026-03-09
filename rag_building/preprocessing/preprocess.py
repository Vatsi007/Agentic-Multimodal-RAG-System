def clean_documents(docs):
    """
    Generic cleaning for ALL documents
    + YouTube-specific noise removal when detected
    """
    cleaned_docs = []

    for doc in docs:
        text = doc.page_content.strip()
        text = text.replace("\r", " ").replace("\n", " ")
        # 🔹 Generic cleaning (existing logic)
        text = " ".join(text.split())

        # 🔹 YouTube-specific cleaning
        source = str(doc.metadata.get("source", "")).lower()
        
        if "youtube" in source:
            min_len = 20
        elif "http" in source:
            min_len = 100
        else:
            # PDFs, local files, others
            min_len = 10
        # -----------------------------
        # Length filter
        # -----------------------------
        if len(text) < min_len:
            continue

        doc.page_content = text
        cleaned_docs.append(doc)
        
        print("DEBUG CLEAN:", source, "final length =", len(text))

    return cleaned_docs




