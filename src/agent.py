"""
Agent that answers questions about the indexed document (see
ingest.py) by orchestrating the tools in tools.py with a direct
tool-calling loop.

The LLM runs locally through LM Studio (an OpenAI-compatible server).
You need LM Studio running with a chat model loaded (see src/config.py)
that supports tool calling.

The agent chooses the appropriate tool for each question and answers
only with information found in the document.
"""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_openai import ChatOpenAI

from config import LMSTUDIO_API_KEY, LMSTUDIO_BASE_URL, LMSTUDIO_CHAT_MODEL
from tools import TOOLS

SYSTEM_PROMPT = """You are an assistant that answers questions ONLY
based on the indexed document.

Always think and respond in English, even if the user asks in another
language. If the user writes in Spanish, silently translate the request
into English before choosing tools or forming search queries.

Use resumen_general_documento for broad or introductory questions, and
buscar_en_documento for specific questions.

If the information does not appear in the tool results, say so
explicitly instead of inventing or filling in missing details.
Respond clearly and cite the PDF page when available."""


@dataclass
class ToolAction:
    tool: str
    tool_input: Any


class ToolCallingAgent:
    def __init__(self, llm: ChatOpenAI):
        self._llm = llm.bind_tools(TOOLS)
        self._tools = {tool.name: tool for tool in TOOLS}

    def invoke(self, inputs: dict[str, Any]) -> dict[str, Any]:
        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=inputs["input"]),
        ]
        intermediate_steps: list[tuple[ToolAction, str]] = []

        for _ in range(6):
            response = self._llm.invoke(messages)
            messages.append(response)

            tool_calls = getattr(response, "tool_calls", None) or []
            if not tool_calls:
                return {
                    "output": response.content,
                    "intermediate_steps": intermediate_steps,
                }

            for tool_call in tool_calls:
                tool_name = tool_call["name"]
                tool_args = tool_call.get("args", {})
                tool = self._tools[tool_name]
                result = tool.invoke(tool_args)
                intermediate_steps.append(
                    (ToolAction(tool=tool_name, tool_input=tool_args), result)
                )
                messages.append(
                    ToolMessage(content=result, tool_call_id=tool_call["id"])
                )

        return {
            "output": "No pude completar la respuesta dentro del límite de herramientas.",
            "intermediate_steps": intermediate_steps,
        }


def build_agent() -> ToolCallingAgent:
    llm = ChatOpenAI(
        base_url=LMSTUDIO_BASE_URL,
        api_key=LMSTUDIO_API_KEY,
        model=LMSTUDIO_CHAT_MODEL,
        temperature=0,
    )
    return ToolCallingAgent(llm)


def _primera_pagina_encontrada(intermediate_steps) -> int | None:
    """Find the first page number mentioned by buscar_en_documento.

    Similarity search returns ordered matches, so the first page number
    is usually the most relevant one.
    """
    for accion, observacion in intermediate_steps:
        if accion.tool == "buscar_en_documento":
            match = re.search(r"\(page (\d+)\)", observacion)
            if match:
                return int(match.group(1))
    return None


def preguntar(agent_executor: ToolCallingAgent, pregunta: str) -> tuple[str, int | None]:
    """Return (answer, PDF page number where the information was found
    or None if it could not be determined)."""
    resultado = agent_executor.invoke({"input": pregunta})
    pagina = _primera_pagina_encontrada(resultado.get("intermediate_steps", []))
    return resultado["output"], pagina
