from pydantic.v1 import SecretStr
OPENROUTER_API_KEY = SecretStr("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")

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

LLM_MODEL = "gpt-4o-mini"

EMBEDDING_MODEL = "text-embedding-3-small"

CHROMA_PERSIST_DIR = "chroma_db"
