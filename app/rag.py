from typing import Tuple, Dict, Any
from langchain_chroma import Chroma
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

from .prompts import ANSWER_PROMPT
from .settings import settings
from .embeddings import get_embeddings

CHAT_MODEL = "Thinking"  # adjust if desired

def _vectorstore():
    embeddings = get_embeddings(settings.OPENAI_API_KEY)
    return Chroma(
        persist_directory=settings.CHROMA_DIR,
        embedding_function=embeddings
    )

def retrieve(query: str, k: int = 4) -> list[dict]:
    vs = _vectorstore()
    docs = vs.similarity_search(query, k=k)
    return [{"text": d.page_content, "source": d.metadata.get("source")} for d in docs]

def generate_answer(context: str, question: str) -> str:
    if not settings.OPENAI_API_KEY:
        # No key -> return extracted context instead of calling an LLM
        return (context[:1000] + "...") if context else "No context found."
    llm = ChatOpenAI(model=CHAT_MODEL, temperature=0.2, api_key=settings.OPENAI_API_KEY)
    prompt = ChatPromptTemplate.from_template(ANSWER_PROMPT)
    msgs = prompt.format_messages(context=context, question=question)
    res = llm.invoke(msgs)
    return res.content

def answer_question(q: str, meta: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
    docs = retrieve(q, k=4)
    context = "\n\n".join(d["text"] for d in docs)
    ans = generate_answer(context, q)
    return ans, {"k": len(docs), "sources": [d.get("source") for d in docs]}
