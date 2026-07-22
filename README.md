# Alura Agente — Asistente RAG sobre el GINA 2026 Strategy Report

Agente de IA que responde preguntas en lenguaje natural sobre el
*Global Strategy for Asthma Management and Prevention (GINA) 2026*,
usando RAG (Retrieval-Augmented Generation) sobre el PDF oficial.

<img src="https://drive.google.com/uc?export=view&id=1lNAVCmNf2yWzCtxeUBh_yMOdIKCbthma" alt="gina-ai">

<img src="https://drive.google.com/uc?export=view&id=1D_C3nR38_bNYoCAVotopY6Iqbx7TR4Gv" alt="gina-ai">

## Arquitectura

```
PDF (GINA 2026) → PyMuPDFLoader → chunks (RecursiveCharacterTextSplitter)
    → embeddings (LM Studio, local) → FAISS (índice vectorial local)
    → herramientas custom (buscar_en_documento, resumen_general_documento)
    → agente orquestador (AgentExecutor + create_tool_calling_agent, LM Studio)
    → interfaz interactiva (Streamlit)
```

RAG puro y 100% local: el LLM y los embeddings corren en LM Studio en
tu propia máquina (sin API keys ni internet), y el agente responde
ÚNICAMENTE con información recuperada del PDF indexado. Si la
respuesta no está en el documento, lo dice explícitamente en vez de
inventar.

**Requisitos previos:** LM Studio instalado, con el servidor local
iniciado (pestaña del servidor → "Start Server") y dos modelos
cargados: uno de **chat** que soporte tool calling (Llama 3.x, Qwen2.5,
Mistral recientes) y uno de **embeddings** (ej. nomic-embed-text).

- **Ingesta** (`src/ingest.py`): carga el PDF con PyMuPDF, lo trocea y
  construye el índice FAISS (se guarda en `./faiss_index`, no hace
  falta reprocesar el PDF en cada corrida).
- **Herramientas** (`src/tools.py`): dos herramientas construidas de
  cero con `@tool`: `buscar_en_documento` (búsquedas puntuales) y
  `resumen_general_documento` (preguntas amplias/introductorias).
- **Agente** (`src/agent.py`): orquesta ambas herramientas con
  `create_tool_calling_agent` + `AgentExecutor`, decidiendo cuál usar
  según la pregunta.
- **Interfaz** (`src/streamlit_app.py`): chat interactivo en Streamlit.

## Ejemplos de preguntas que puede resolver

- "¿Cuáles son los criterios GINA 2026 para clasificar el asma
  difícil de tratar?"
- "¿Qué cambios introduce esta edición respecto al step-up de
  tratamiento en niños de 6 a 11 años?"
- "¿De qué trata este documento?" (dispara la herramienta de resumen)

*(Completar esta sección con preguntas y respuestas reales una vez
que corras el agente — es parte de la entrega.)*

## Instalación y uso local

1. Clonar el repo e instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```
2. Abrir LM Studio, cargar un modelo de chat y uno de embeddings, e
   iniciar el servidor local (pestaña del servidor, botón "Start
   Server"). Anotar el nombre exacto de cada modelo.
3. Copiar `.env.example` a `.env` y completar `LMSTUDIO_CHAT_MODEL` y
   `LMSTUDIO_EMBEDDING_MODEL` con esos nombres.
4. Descargar el PDF y colocarlo en `data/`, por ejemplo:
   `data/GINA-2026-Strategy-Report.pdf`
5. Generar el índice FAISS (solo la primera vez, o si cambiás el
   documento):
   ```bash
   python src/ingest.py --file data/GINA-2026-Strategy-Report.pdf
   ```
6. Correr la interfaz:
   ```bash
   streamlit run src/streamlit_app.py
   ```

## Deploy (pendiente)

Deploy en OCI Compute — completar con el enlace o captura de pantalla
de la app corriendo en la nube una vez hecho ese paso del challenge.

## Notas

- Documento fuente: GINA 2026 Strategy Report
  (ginasthma.org). Se usa únicamente con fines educativos/demostrativos.
- Este proyecto no reemplaza el criterio clínico ni las guías locales
  (SAP, MSAL); es una herramienta de consulta rápida sobre el texto
  del documento indexado.
