"""
Interactive Streamlit UI: the PDF on the left (jumping automatically
to the page where the agent found the answer), and the chat on the
right.

Usage:
    streamlit run src/streamlit_app.py

Run this AFTER generating the FAISS index with ingest.py.
"""

from __future__ import annotations

from pathlib import Path

import fitz
import streamlit as st
from agent import build_agent, preguntar

st.set_page_config(page_title="Alura Agent - GINA 2026", page_icon="🫁", layout="wide")
st.caption("English / Español")

AGENT_SESSION_VERSION = "2026-07-22-1"
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@st.cache_data(show_spinner=False)
def _leer_pdf(ruta: str) -> bytes:
    with open(ruta, "rb") as f:
        return f.read()


@st.cache_data(show_spinner=False)
def _render_pdf_page(ruta: str, pagina: int) -> tuple[bytes, int, int]:
    with fitz.open(ruta) as documento:
        total_paginas = documento.page_count
        pagina_index = max(0, min(pagina - 1, total_paginas - 1))
        page = documento.load_page(pagina_index)
        pixmap = page.get_pixmap(matrix=fitz.Matrix(1.8, 1.8), alpha=False)
        return pixmap.tobytes("png"), pagina_index + 1, total_paginas


def mostrar_pdf(ruta: Path, pagina: int | None) -> None:
    pagina_objetivo = pagina or 1
    image_bytes, pagina_renderizada, total_paginas = _render_pdf_page(
        str(ruta), pagina_objetivo
    )
    st.image(image_bytes, use_container_width=True)
    st.caption(f"Showing page {pagina_renderizada} of {total_paginas}")
    st.download_button(
        "Download PDF",
        data=_leer_pdf(str(ruta)),
        file_name=ruta.name,
        mime="application/pdf",
        use_container_width=True,
    )
    if pagina:
        st.caption(f"📍 Jumping to page {pagina} (if your browser supports it)")


if "pagina_actual" not in st.session_state:
    st.session_state.pagina_actual = None

col_pdf, col_chat = st.columns([1, 1])

with col_pdf:
    st.subheader("📄 Document")
    pdfs = list(DATA_DIR.glob("*.pdf"))
    if pdfs:
        mostrar_pdf(pdfs[0], st.session_state.pagina_actual)
    else:
        st.warning("No PDF found in data/. Put the file there.")

with col_chat:
    st.subheader("💬 Questions")
    st.caption("The agent answers only with what it finds in the document.")

    if st.session_state.get("agent_session_version") != AGENT_SESSION_VERSION:
        st.session_state.agent_executor = build_agent()
        st.session_state.agent_session_version = AGENT_SESSION_VERSION

    if "agent_executor" not in st.session_state:
        with st.spinner("Loading the agent..."):
            st.session_state.agent_executor = build_agent()
            st.session_state.agent_session_version = AGENT_SESSION_VERSION

    if "historial" not in st.session_state:
        st.session_state.historial = []

    chat_container = st.container(height=550)
    with chat_container:
        for autor, mensaje in st.session_state.historial:
            with st.chat_message(autor):
                st.markdown(mensaje)

    pregunta = st.chat_input("Write your question about the document...")

    if pregunta:
        st.session_state.historial.append(("user", pregunta))
        with chat_container:
            with st.chat_message("user"):
                st.markdown(pregunta)
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    respuesta, pagina = preguntar(
                        st.session_state.agent_executor, pregunta
                    )
                    st.markdown(respuesta)
                    if pagina:
                        st.caption(f"📍 Found on page {pagina}")
        st.session_state.historial.append(("assistant", respuesta))

        # Update the target page and rerun so the PDF iframe re-renders
        # with the new #page=N fragment.
        if pagina and pagina != st.session_state.pagina_actual:
            st.session_state.pagina_actual = pagina
            st.rerun()
