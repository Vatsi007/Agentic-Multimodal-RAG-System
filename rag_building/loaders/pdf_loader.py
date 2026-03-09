from langchain_community.document_loaders import PDFPlumberLoader

def load_pdf(path: str):
    loader = PDFPlumberLoader(path)
    return loader.load()
