"""
Embeddings provider factory.

Soporta:
- HuggingFace (recomendado para cloud)
- LM Studio (local)
"""

from langchain_openai import OpenAIEmbeddings
from langchain_huggingface import HuggingFaceEmbeddings

from .config import (
    EMBEDDING_PROVIDER,
    HF_EMBEDDING_MODEL,
)


def get_embeddings():

    if EMBEDDING_PROVIDER == "huggingface":

        return HuggingFaceEmbeddings(
            model_name=HF_EMBEDDING_MODEL
        )

    else:
        raise ValueError(
            f"Proveedor de embeddings desconocido: {EMBEDDING_PROVIDER}"
        )