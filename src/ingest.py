"""
Ingesta del documento (GINA 2026 Strategy Report u otro PDF).

Uso:
    python src/ingest.py --file data/GINA-2026-Strategy-Report.pdf

Este script:
1. Carga el PDF con PyMuPDF.
2. Lo divide en fragmentos (chunks) manejables.
3. Genera embeddings CON LM STUDIO (local) y los guarda en un índice
   FAISS local (carpeta ./faiss_index), para no tener que reprocesar
   el PDF cada vez que corramos el agente.

Requiere: LM Studio corriendo con el servidor local iniciado y un
modelo de EMBEDDINGS cargado (ver src/config.py).
"""

import argparse
import os

from langchain_community.document_loaders import PyMuPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import LMSTUDIO_API_KEY, LMSTUDIO_BASE_URL, LMSTUDIO_EMBEDDING_MODEL

INDEX_DIR = "faiss_index"


def build_vectorstore(file_path: str) -> None:
    print(f"Cargando documento: {file_path}")
    loader = PyMuPDFLoader(file_path)
    documentos = loader.load()
    print(f"Páginas cargadas: {len(documentos)}")

    # Documentos técnicos largos (como el GINA) rinden mejor con chunks
    # de 800-1200 caracteres y solapamiento, para no cortar una
    # recomendación clínica a la mitad.
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(documentos)
    print(f"Fragmentos generados: {len(chunks)}")

    embeddings = OpenAIEmbeddings(
        base_url=LMSTUDIO_BASE_URL,
        api_key=LMSTUDIO_API_KEY,
        model=LMSTUDIO_EMBEDDING_MODEL,
        check_embedding_ctx_length=False,  # necesario para servidores no-OpenAI
    )

    vectorstore = FAISS.from_documents(chunks, embeddings)
    vectorstore.save_local(INDEX_DIR)
    print(f"Índice FAISS creado en ./{INDEX_DIR}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True, help="Ruta al PDF a indexar")
    args = parser.parse_args()

    if not os.path.exists(args.file):
        raise FileNotFoundError(
            f"No encontré {args.file}. Descargá el PDF y colocalo en /data."
        )

    build_vectorstore(args.file)
