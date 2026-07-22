# 🫁 GINA 2026 AI Agent — Medical RAG Assistant

<div align="center">

<a href="https://gina-ai.streamlit.app/">
  <img src="https://static.streamlit.io/badges/streamlit_badge_black_white.svg" alt="Streamlit App">
</a>

<a href="https://www.aluracursos.com/">
  <img src="https://img.shields.io/badge/Alura%20Latam-Tech%20AI%20Builder-blue?style=for-the-badge" alt="Alura Latam">
</a>

<br>

<img src="https://img.shields.io/badge/Python-3.10+-F6D049?style=for-the-badge&logo=python&logoColor=3776AB">
<img src="https://img.shields.io/badge/LangChain-0.3-1C3C3C?style=for-the-badge">
<img src="https://img.shields.io/badge/Streamlit-1.60-FF4B4B?style=for-the-badge&logo=streamlit">
<img src="https://img.shields.io/badge/Google_GenAI-Gemini-8E75B2?style=for-the-badge&logo=google">
<img src="https://img.shields.io/badge/Groq-Fast_AI-F55036?style=for-the-badge">
<img src="https://img.shields.io/badge/HuggingFace-Embeddings-F9AB00?style=for-the-badge&logo=huggingface">
<img src="https://img.shields.io/badge/FAISS-Vector_DB-0062FF?style=for-the-badge">

</div>

---

> 🎓 Project developed as part of the **"Alura Latam Tech AI Builder"** challenge

---

## 🌐 Live Demo

👉 https://gina-ai.streamlit.app/

<div align="center">
  <img src="https://drive.google.com/uc?export=view&id=1lNAVCmNf2yWzCtxeUBh_yMOdIKCbthma" width="45%">
  <img src="https://drive.google.com/uc?export=view&id=1D_C3nR38_bNYoCAVotopY6Iqbx7TR4Gv" width="45%">
</div>

---

## 📝 Description

**GINA 2026 AI Agent** is an AI-powered assistant that answers natural language questions about the document:

> *Global Strategy for Asthma Management and Prevention (GINA 2026)*

It uses a **RAG (Retrieval-Augmented Generation)** architecture to ensure:

- ✅ Evidence-based responses  
- ❌ No hallucinations  

---

## ✨ Features

- 🔒 Responses limited to the document  
- 🧠 RAG with FAISS (local semantic search)  
- 🛠️ Intelligent Tool Calling  
- ⚡ Multi-LLM:
  - Groq (fast)  
  - Google Gemini (reasoning)  
- 📊 Embeddings with HuggingFace  
- 📖 **Dynamic PDF Navigation:** The interface splits the screen to display the original document alongside the chat. When generating a response, **the viewer automatically jumps to the exact page** from which the information was extracted, allowing instant source verification.  
- 🔒 **Context-limited responses:** If the information is not in the document, the agent explicitly states it instead of inventing (zero hallucinations).  
- 🛠️ **Intelligent Tool Calling:** Ability to decide whether to perform a targeted search or a general summary depending on the user’s question.  
- 🚀 **Multi-Provider LLM:** Supports ultra-fast models via **Groq**, advanced reasoning with **Google GenAI (Gemini)**, and embedding processing using **HuggingFace**.  

---

## 🏗️ Architecture

```mermaid
flowchart LR
    A[GINA 2026 PDF] --> B[PyMuPDF Extraction]
    B --> C[Chunking]
    C --> D[HuggingFace Embeddings]
    D --> E[FAISS Index]
    E --> F[LangChain Agent]
    F --> G[LLM Groq / Gemini]
    G --> H[Streamlit UI]
```
---

## 🛠️ Tech Stack

- langchain  
- langchain-core  
- langchain-groq  
- langchain-google-genai  
- langchain-huggingface  
- faiss-cpu  
- pymupdf  
- streamlit  
- python-dotenv  
- pydantic  
- numpy  

---

## 💬 Examples

### 🔎 Specific Query
**User:**  
> What are the criteria for difficult-to-treat asthma?

**Agent:**  
> It is defined as uncontrolled asthma despite medium-to-high dose ICS + another controller...

---

### 👶 Pediatrics
**User:**  
> Rescue treatment in children aged 6–11 years

**Agent:**  
> ICS-formoterol or SABA + ICS...

---

### 📚 General
**User:**  
> What is the document about?

**Agent:**  
> It is a global clinical guideline on asthma management...

---

## 🚀 Installation

### 1. Clone

    git clone https://github.com/LautaroNSantillan/gina-ai.git
    cd gina-ai

### 2. Environment

    # Windows
    python -m venv venv
    venv\Scripts\activate

    # Mac/Linux
    python3 -m venv venv
    source venv/bin/activate

### 3. Dependencies

    pip install -r requirements.txt

---

## 🔐 Environment Variables

    cp .env.example .env

Edit `.env`:

    GOOGLE_API_KEY=your_api_key
    GROQ_API_KEY=your_api_key

---

## ⚠️ FAISS in Deployment

If you use Streamlit Cloud:

- ❌ It does not work without the index  
- ✔️ Options:
  - upload `/faiss_index`  
  - generate at runtime  
  - fallback without FAISS  

---

## 🧠 Ingestion

    python src/ingest.py --file data/GINA-2026-Strategy-Report.pdf

Generates:

    faiss_index/
     ├── index.faiss
     ├── index.pkl

---

## ▶️ Run

    streamlit run src/streamlit_app.py

👉 http://localhost:8501  

---

## ⚠️ Disclaimer

- Educational project  
- Not a medical device  
- Does not replace clinical judgment  
- Source: https://ginasthma.org  

---
## 👨‍💻 Author

**Lautaro Santillán 🚀**
