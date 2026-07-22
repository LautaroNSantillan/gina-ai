"""
Agent that answers questions about the indexed document (see
ingest.py) by orchestrating the tools in tools.py with a direct
tool-calling loop.

The LLM runs through a cloud provider (Groq/Gemini)
with tool-calling support.

The agent chooses the appropriate tool for each question and answers
only with information found in the document.
"""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage

from .llm_provider import get_llm
from .tools import TOOLS


SYSTEM_PROMPT = """You are an assistant that answers questions ONLY
based on the indexed document.

Always think and respond in English, even if the user asks in another
language. If the user writes in Spanish, silently translate the request
into English before choosing tools or forming search queries.

Rules:
- For definitions, medical concepts, treatments, diagnoses, doses, or recommendations ALWAYS use buscar_en_documento.
- Use resumen_general_documento ONLY when the user asks about the document itself, its structure, or general overview.

If the information does not appear in the tool results, say so
explicitly instead of inventing or filling in missing details.

Respond clearly and cite the PDF page when available."""


TRANSLATION_TO_EN_PROMPT = """Translate the user's text to natural,
clear English.

Rules:
- Output only the translation.
- Preserve meaning exactly.
- Preserve numbers, page references, names, and quotes.
"""


TRANSLATION_TO_ES_PROMPT = """Traduce el texto al español natural y
claro.

Reglas:
- Devuelve solo la traducción.
- Mantén exactamente el significado.
- Conserva números, referencias de página, nombres y citas.
"""


@dataclass
class ToolAction:
    tool: str
    tool_input: Any


class ToolCallingAgent:

    def __init__(self, llm):
        self._llm = llm.bind_tools(TOOLS)
        self._translator = llm
        self._tools = {
            tool.name: tool
            for tool in TOOLS
        }


    def _translate(
        self,
        text: str,
        target_language: str
    ) -> str:

        if target_language == "en":
            prompt = TRANSLATION_TO_EN_PROMPT
        else:
            prompt = TRANSLATION_TO_ES_PROMPT


        response = self._translator.invoke(
            [
                SystemMessage(content=prompt),
                HumanMessage(content=text),
            ]
        )

        return response.content.strip()


    def _looks_spanish(self, text: str) -> bool:

        lowered = f" {text.lower()} "

        markers = (
            " ¿",
            " ¡",
            " á",
            " é",
            " í",
            " ó",
            " ú",
            " ñ",
            " el ",
            " la ",
            " de ",
            " que ",
            " y ",
            " en ",
            " para ",
            " con ",
            " por ",
            " los ",
            " las ",
            " del ",
            " al ",
        )

        return any(
            marker in lowered
            for marker in markers
        )


    def invoke(
        self,
        inputs: dict[str, Any]
    ) -> dict[str, Any]:

        user_input = inputs["input"]

        input_is_spanish = self._looks_spanish(
            user_input
        )


        translated_input = (
            self._translate(
                user_input,
                "en"
            )
            if input_is_spanish
            else user_input
        )


        messages = [
            SystemMessage(
                content=SYSTEM_PROMPT
            ),
            HumanMessage(
                content=translated_input
            ),
        ]


        intermediate_steps = []


        for _ in range(6):

            print(f"\n===== STEP {step} =====")

            response = self._llm.invoke(messages)

            print("CONTENT:")
            print(response.content)

            print("TOOL CALLS:")
            print(response.tool_calls)

            messages.append(response)


            tool_calls = (
                getattr(
                    response,
                    "tool_calls",
                    None
                )
                or []
            )


            if not tool_calls:

                return {
                    "output": response.content,
                    "intermediate_steps": intermediate_steps,
                }


            for tool_call in tool_calls:

                tool_name = tool_call["name"]

                tool_args = tool_call.get(
                    "args",
                    {}
                )


                tool = self._tools[tool_name]


                result = tool.invoke(
                    tool_args
                )


                intermediate_steps.append(
                    (
                        ToolAction(
                            tool=tool_name,
                            tool_input=tool_args,
                        ),
                        result,
                    )
                )


                messages.append(
                    ToolMessage(
                        content=result,
                        tool_call_id=tool_call["id"],
                    )
                )


        return {
            "output": "I couldn't complete the answer within the tool limit.",
            "intermediate_steps": intermediate_steps,
        }



def build_agent() -> ToolCallingAgent:

    llm = get_llm()

    return ToolCallingAgent(llm)



def _primera_pagina_encontrada(
    intermediate_steps
) -> int | None:

    """
    Find first page number mentioned
    by buscar_en_documento.
    """

    for accion, observacion in intermediate_steps:

        if accion.tool == "buscar_en_documento":

            match = re.search(
                r"\(page (\d+)\)",
                observacion
            )

            if match:
                return int(match.group(1))

    return None



def preguntar(
    agent_executor: ToolCallingAgent,
    pregunta: str
) -> tuple[str, int | None]:

    resultado = agent_executor.invoke(
        {
            "input": pregunta
        }
    )


    pagina = _primera_pagina_encontrada(
        resultado.get(
            "intermediate_steps",
            []
        )
    )


    respuesta = resultado["output"]


    if agent_executor._looks_spanish(
        pregunta
    ):
        respuesta = agent_executor._translate(
            respuesta,
            "es"
        )


    return respuesta, pagina