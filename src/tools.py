"""
Agent tools, built from scratch with LangChain's @tool decorator.

All tools query ONLY the document's FAISS index.
The agent has no access to the internet or external knowledge.
"""

from langchain_community.vectorstores import FAISS
from langchain_core.tools import tool

from .embeddings import get_embeddings
from .ingest import INDEX_DIR


# =========================
# LOAD VECTORSTORE
# =========================

_embeddings = get_embeddings()

_vectorstore = FAISS.load_local(
    INDEX_DIR,
    _embeddings,
    allow_dangerous_deserialization=True,
)


# =========================
# HELPERS
# =========================

def _numero_pagina(doc) -> str:
    """
    PyMuPDF starts pages at 0.
    Convert to user-facing page numbers.
    """

    pagina = doc.metadata.get("page")

    return (
        str(pagina + 1)
        if isinstance(pagina, int)
        else "?"
    )


# =========================
# TOOLS
# =========================

@tool
def buscar_en_documento(pregunta: str) -> str:
    """
    Search the indexed document for relevant passages
    to answer specific questions.

    Use for:
    - definitions
    - classifications
    - doses
    - recommendations
    - tables
    - clinical details
    """

    resultados = _vectorstore.similarity_search(
        pregunta,
        k=4,
    )

    if not resultados:
        return "No relevant passages were found in the document."


    return "\n\n---\n\n".join(
        f"(page {_numero_pagina(doc)}) {doc.page_content}"
        for doc in resultados
    )


@tool
def resumen_general_documento() -> str:
    """
    Return a general overview of the document.

    Use for:
    - introduction questions
    - document purpose
    - organization
    - general summary
    """

    resultados = _vectorstore.similarity_search(
        "general summary, table of contents, document objective",
        k=5,
    )


    return "\n\n---\n\n".join(
        doc.page_content
        for doc in resultados
    )


TOOLS = [
    buscar_en_documento,
    resumen_general_documento,
]