"""
Streamlit App: GINA 2026 RAG Chat + PDF Viewer
"""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from pathlib import Path
import fitz
import streamlit as st

from src.agent import build_agent, preguntar

# =========================
# CONFIG
# =========================
st.set_page_config(
    page_title="GINA 2026 AI Assistant",
    page_icon="🫁",
    layout="wide"
)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

st.title("🫁 GINA 2026 AI Assistant")
st.caption("AI-powered clinical assistant for asthma guidelines")

# =========================
# SESSION STATE
# =========================
if "pagina_actual" not in st.session_state:
    st.session_state.pagina_actual = None

if "historial" not in st.session_state:
    st.session_state.historial = []

if "agent_executor" not in st.session_state:
    with st.spinner("Loading AI agent..."):
        st.session_state.agent_executor = build_agent()

# =========================
# PDF FUNCTIONS
# =========================
@st.cache_data
def leer_pdf(ruta):
    with open(ruta, "rb") as f:
        return f.read()


@st.cache_data
def render_pdf_page(ruta, pagina):
    with fitz.open(ruta) as doc:
        total = doc.page_count
        index = max(0, min(pagina - 1, total - 1))
        page = doc.load_page(index)
        pix = page.get_pixmap(matrix=fitz.Matrix(1.8, 1.8))
        return pix.tobytes("png"), index + 1, total


def mostrar_pdf(ruta, pagina):
    pagina = pagina or 1
    img, pag, total = render_pdf_page(str(ruta), pagina)

    st.image(img, use_container_width=True)
    st.caption(f"Page {pag} of {total}")

    st.download_button(
        "Download PDF",
        data=leer_pdf(str(ruta)),
        file_name=ruta.name
    )

# =========================
# LAYOUT
# =========================
col_pdf, col_chat = st.columns([1, 1])

# =========================
# LEFT: PDF
# =========================
with col_pdf:
    st.subheader("📄 Document")

    pdfs = list(DATA_DIR.glob("*.pdf"))

    if pdfs:
        mostrar_pdf(pdfs[0], st.session_state.pagina_actual)
    else:
        st.warning("No PDF found in data/")

# =========================
# RIGHT: CHAT
# =========================
with col_chat:
    st.subheader("💬 Chat")
    st.caption("Ask questions about the GINA guideline")

    # mensaje inicial
    if not st.session_state.historial:
        st.info("💡 Try a quick question below")

    # -------------------------
    # QUICK QUESTIONS 🚀
    # -------------------------
    st.markdown("### ⚡ Quick questions")

    pregunta = None

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🫁 What is asthma?"):
            pregunta = "What is asthma?"

        if st.button("📊 How many steps does asthma treatment have?"):
            pregunta = "How many treatment steps are defined in the GINA guidelines and give a brief explanation of each?"

    with col2:
        if st.button("🚨 Asthma exacerbation management"):
            pregunta = "How to act in an asthma exacerbation?"

        if st.button("💊 Overview of asthma medications"):
            pregunta = "Give an overview of the main pharmacological treatments used in asthma according to GINA"

    # -------------------------
    # CHAT HISTORY
    # -------------------------
    chat_container = st.container(height=500)

    with chat_container:
        for role, msg in st.session_state.historial:
            with st.chat_message(role):
                st.markdown(msg)

    # -------------------------
    # INPUT
    # -------------------------
    user_input = st.chat_input("Write your question...")

    if user_input:
        pregunta = user_input

    # =========================
    # HANDLE QUESTION
    # =========================
    if pregunta:
        st.session_state.historial.append(("user", pregunta))

        with chat_container:
            with st.chat_message("user"):
                st.markdown(pregunta)

            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    respuesta, pagina = preguntar(
                        st.session_state.agent_executor,
                        pregunta
                    )

                    st.markdown(respuesta)

                    if pagina:
                        st.caption(f"📍 Source: page {pagina}")

        st.session_state.historial.append(("assistant", respuesta))

        if pagina:
            st.session_state.pagina_actual = pagina
            st.rerun()

# =========================
# STYLES
# =========================
st.markdown("""
<style>
.stChatMessage {
    border-radius: 12px;
    padding: 10px;
    margin-bottom: 8px;
}
</style>
""", unsafe_allow_html=True)