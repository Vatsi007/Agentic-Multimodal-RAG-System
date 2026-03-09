from rag_building.loaders.youtube_loader import load_youtube
from rag_building.loaders.pdf_loader import load_pdf
from rag_building.loaders.web_loader import load_web
from rag_building.utils.input_router import detect_input_type

def load_user_input(user_input: str):
    input_type = detect_input_type(user_input)

    if input_type == "youtube":
        return load_youtube(user_input)

    elif input_type == "pdf":
        return load_pdf(user_input)

    elif input_type == "web":
        return load_web(user_input)
