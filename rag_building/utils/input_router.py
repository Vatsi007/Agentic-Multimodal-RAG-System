def detect_input_type(user_input: str) -> str:
    user_input = user_input.strip().strip('"').strip("'")
    if user_input.startswith("http"):
        if "youtube.com" in user_input or "youtu.be" in user_input:
            return "youtube"
        else:
            return "web"
    elif user_input.endswith(".pdf"):
        return "pdf"
    else:
        raise ValueError("Unsupported input type")
