"""
LLM provider factory.

Primary:
- Groq

Fallback:
- Gemini
"""

from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI

from .config import (
    GROQ_API_KEY,
    GROQ_MODEL,
    GEMINI_API_KEY,
    GEMINI_MODEL,
)


def get_llm():

    if not GROQ_API_KEY and not GEMINI_API_KEY:
        raise ValueError(
            "No hay ningún proveedor LLM configurado"
        )


    # =========================
    # GROQ (principal)
    # =========================

    if GROQ_API_KEY:

        groq = ChatGroq(
            api_key=GROQ_API_KEY,
            model=GROQ_MODEL,
            temperature=0,
        )

        # Si existe Gemini, lo dejamos como fallback
        if GEMINI_API_KEY:

            gemini = ChatGoogleGenerativeAI(
                google_api_key=GEMINI_API_KEY,
                model=GEMINI_MODEL,
                temperature=0,
            )

            return groq.with_fallbacks(
                [gemini]
            )

        return groq


    # =========================
    # GEMINI solamente
    # =========================

    return ChatGoogleGenerativeAI(
        google_api_key=GEMINI_API_KEY,
        model=GEMINI_MODEL,
        temperature=0,
    )