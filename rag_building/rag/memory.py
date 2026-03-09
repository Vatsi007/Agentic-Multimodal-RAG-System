from langchain.memory import ConversationSummaryBufferMemory
from langchain_openai import ChatOpenAI
from rag_building.config_settings.settings import *


def get_memory():
    llm = ChatOpenAI(
        model=LLM_MODEL,
        api_key=OPENROUTER_API_KEY,
        base_url=OPENROUTER_BASE_URL,
        temperature=0
    )

  
    memory_args = {
        "llm": llm,
        "max_token_limit": 800,
        "memory_key": "chat_history",
        "return_messages": True
    }
    return ConversationSummaryBufferMemory(**memory_args)
