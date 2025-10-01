from typing import Any, Optional

def get_embeddings(api_key: Optional[str]) -> Any:
    """
    Returns a LangChain-compatible embedding object.
    - If OPENAI_API_KEY is present, use OpenAIEmbeddings (text-embedding-3-small).
    - Otherwise, use FastEmbedEmbeddings (local CPU).
    """
    if api_key:
        from langchain_openai import OpenAIEmbeddings
        return OpenAIEmbeddings(model="text-embedding-3-small", api_key=api_key)
    else:
        # Local, free, CPU-friendly
        from langchain_community.embeddings import FastEmbedEmbeddings
        return FastEmbedEmbeddings()
