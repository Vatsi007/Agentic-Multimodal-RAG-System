from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI
from prompt_toolkit import prompt
from rag_building.config_settings.settings import *


def build_hyde(base_retriever):
    
    llm = ChatOpenAI(
        model=LLM_MODEL,
        api_key=OPENROUTER_API_KEY,
        base_url=OPENROUTER_BASE_URL,
        temperature=0
    )

    
    template = """Please write a scientific paper passage to answer the question.
    Question: {question}
    Passage:"""
    prompt = ChatPromptTemplate.from_template(template)



    hyde_generator = (prompt | llm) | StrOutputParser()

    class HydeRetriever:
        def __init__(self, base_retriever, generator):
            self.base = base_retriever
            self.generator = generator

        def get_relevant_documents(self, query: str):
            hypothetical_doc = self.generator.invoke({"question": query})
            if not isinstance(hypothetical_doc, str):
                hypothetical_doc = str(hypothetical_doc)
            return self.base.get_relevant_documents(hypothetical_doc)

    return HydeRetriever(base_retriever, hyde_generator)