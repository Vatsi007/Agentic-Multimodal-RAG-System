from typing import List
from langchain_core.documents import Document
from langchain_community.document_loaders import WebBaseLoader


def load_web(url: str) -> List[Document]:
    """
    Loads RAW web page content.
    Splits Wikipedia pages so the LEAD paragraph is preserved.
    """

    loader = WebBaseLoader(web_paths=[url])
    docs = loader.load()

    output_docs: List[Document] = []

    for doc in docs:
        text = doc.page_content.strip()

        # Split paragraphs
        paragraphs = [p.strip() for p in text.split("\n\n") if len(p.strip()) > 50]

        if not paragraphs:
            continue

        # 🔑 FIRST PARAGRAPH = LEAD (facts like DOB, name)
        lead = paragraphs[0]

        output_docs.append(
            Document(
                page_content=lead,
                metadata={
                    "source": url,
                    "type": "web_page_lead",
                    "section": "lead",
                },
            )
        )

        # Rest of content
        remaining = " ".join(paragraphs[1:])

        if len(remaining) > 200:
            output_docs.append(
                Document(
                    page_content=remaining,
                    metadata={
                        "source": url,
                        "type": "web_page_body",
                        "section": "body",
                    },
                )
            )

    return output_docs
