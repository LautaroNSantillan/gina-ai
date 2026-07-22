"""
Agent tools, built from scratch with LangChain's @tool decorator.
All tools query ONLY the document's FAISS index — the agent has no
access to the internet or external knowledge.
"""

from langchain_community.vectorstores import FAISS
from langchain_core.tools import tool
from langchain_openai import OpenAIEmbeddings

from config import LMSTUDIO_API_KEY, LMSTUDIO_BASE_URL, LMSTUDIO_EMBEDDING_MODEL
from ingest import INDEX_DIR

_embeddings = OpenAIEmbeddings(
    base_url=LMSTUDIO_BASE_URL,
    api_key=LMSTUDIO_API_KEY,
    model=LMSTUDIO_EMBEDDING_MODEL,
    check_embedding_ctx_length=False,
)
_vectorstore = FAISS.load_local(
    INDEX_DIR, _embeddings, allow_dangerous_deserialization=True
)


def _numero_pagina(doc) -> str:
    # PyMuPDF numbers pages from 0; display them to users in base 1.
    pagina = doc.metadata.get("page")
    return str(pagina + 1) if isinstance(pagina, int) else "?"


@tool
def buscar_en_documento(pregunta: str) -> str:
    """Search the indexed document for the most relevant passages to
    answer a specific question (definitions, classifications, doses,
    recommendations, tables, etc.). Use this tool for ANY specific
    question about the document's content."""
    resultados = _vectorstore.similarity_search(pregunta, k=4)
    if not resultados:
        return "No relevant passages were found in the document."
    return "\n\n---\n\n".join(
        f"(page {_numero_pagina(doc)}) {doc.page_content}" for doc in resultados
    )


@tool
def resumen_general_documento() -> str:
    """Return a general overview of the document (what it is about,
    how it is organized). Use this tool for broad or introductory
    questions, instead of buscar_en_documento."""
    # Take a representative sample: early chunks usually include the
    # table of contents or executive summary.
    resultados = _vectorstore.similarity_search(
        "general summary, table of contents, document objective", k=5
    )
    return "\n\n---\n\n".join(doc.page_content for doc in resultados)


TOOLS = [buscar_en_documento, resumen_general_documento]
