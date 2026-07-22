"""
Configuración de conexión a LM Studio (servidor local, compatible con
la API de OpenAI). Ajustá estos valores según lo que tengas cargado
en LM Studio -> pestaña "Developer"/servidor.
"""

import os

from dotenv import load_dotenv

load_dotenv()

# URL del servidor local de LM Studio (por defecto no hace falta tocarla)
LMSTUDIO_BASE_URL = os.getenv("LMSTUDIO_BASE_URL", "http://localhost:1234/v1")

# LM Studio no valida esta key, pero la librería openai exige que
# el campo no esté vacío.
LMSTUDIO_API_KEY = "lm-studio"

# Nombre EXACTO del modelo de chat cargado en LM Studio. Lo ves en la
# barra superior de LM Studio o en la pestaña del servidor.
LMSTUDIO_CHAT_MODEL = os.getenv("LMSTUDIO_CHAT_MODEL", "REEMPLAZAR-nombre-del-modelo-de-chat")

# Nombre EXACTO del modelo de embeddings cargado en LM Studio
# (ej. "text-embedding-nomic-embed-text-v1.5").
LMSTUDIO_EMBEDDING_MODEL = os.getenv(
    "LMSTUDIO_EMBEDDING_MODEL", "REEMPLAZAR-nombre-del-modelo-de-embeddings"
)
