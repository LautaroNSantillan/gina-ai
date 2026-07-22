"""
Configuración general del proyecto.

LLM:
- Groq (principal)
- Gemini (fallback/opcional)

Embeddings:
- HuggingFace
"""

import os
from dotenv import load_dotenv

load_dotenv()


# =========================
# LLM PROVIDER
# =========================

LLM_PROVIDER = os.getenv(
    "LLM_PROVIDER",
    "groq"
)


# =========================
# GROQ
# =========================

GROQ_API_KEY = os.getenv(
    "GROQ_API_KEY"
)

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile"
)


# =========================
# GEMINI
# =========================

GEMINI_API_KEY = os.getenv(
    "GEMINI_API_KEY"
)

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.0-flash"
)


# =========================
# EMBEDDINGS
# =========================

EMBEDDING_PROVIDER = os.getenv(
    "EMBEDDING_PROVIDER",
    "huggingface"
)


HF_EMBEDDING_MODEL = os.getenv(
    "HF_EMBEDDING_MODEL",
    "sentence-transformers/all-MiniLM-L6-v2"
)