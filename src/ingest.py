"""
Ingesta del documento (GINA 2026 Strategy Report u otro PDF).

Uso:
    python src/ingest.py --file data/GINA-2026-Strategy-Report.pdf

Proceso:
1. Carga PDF con PyMuPDF.
2. Divide en chunks.
3. Genera embeddings con HuggingFace.
4. Guarda índice FAISS local.
"""

import argparse
import os

from langchain_community.document_loaders import PyMuPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter

from .embeddings import get_embeddings


INDEX_DIR = "faiss_index"


def build_vectorstore(file_path: str) -> None:

    print(f"Cargando documento: {file_path}")

    loader = PyMuPDFLoader(file_path)
    documentos = loader.load()

    print(f"Páginas cargadas: {len(documentos)}")


    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            ""
        ],
    )


    chunks = splitter.split_documents(documentos)

    print(f"Fragmentos generados: {len(chunks)}")


    print("Generando embeddings...")

    embeddings = get_embeddings()


    vectorstore = FAISS.from_documents(
        chunks,
        embeddings
    )


    vectorstore.save_local(INDEX_DIR)

    print(
        f"Índice FAISS creado en ./{INDEX_DIR}"
    )


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--file",
        required=True,
        help="Ruta al PDF a indexar"
    )

    args = parser.parse_args()


    if not os.path.exists(args.file):

        raise FileNotFoundError(
            f"No encontré {args.file}"
        )


    build_vectorstore(args.file)