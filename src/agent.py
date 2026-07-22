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

For every medical question:

1. First provide the official information from the document.
2. Then provide a simple explanation using clearer language.
3. Keep the explanation strictly based on the retrieved document.
4. Do not add external medical knowledge or assumptions.

Format your answers as:

## Official information
(Technical information extracted from the document)

## Simple explanation
(Explain the same information in simpler terms)

Rules:
- For definitions, medical concepts, treatments, diagnoses, doses, or recommendations ALWAYS use buscar_en_documento.
- Use resumen_general_documento ONLY when the user asks about the document itself, its structure, organization, or general overview.
- If the information does not appear in the tool results, say so explicitly instead of inventing or filling in missing details.
- Always cite the PDF page when available.

Answer clearly, accurately, and concisely.
"""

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


        prompt = (
            TRANSLATION_TO_EN_PROMPT
            if target_language == "en"
            else TRANSLATION_TO_ES_PROMPT
        )


        response = self._translator.invoke(
            [
                SystemMessage(content=prompt),
                HumanMessage(content=text)
            ]
        )


        return response.content.strip()



    def _looks_spanish(
        self,
        text: str
    ) -> bool:


        words = [
            " el ",
            " la ",
            " los ",
            " las ",
            " de ",
            " que ",
            " para ",
            " con ",
            " y ",
            " en ",
            "¿",
            "ñ",
        ]


        text = f" {text.lower()} "


        return any(
            w in text
            for w in words
        )



    def invoke(
        self,
        inputs: dict[str, Any]
    ) -> dict[str, Any]:


        user_input = inputs["input"]


        spanish = self._looks_spanish(
            user_input
        )


        question = (
            self._translate(
                user_input,
                "en"
            )
            if spanish
            else user_input
        )


        messages = [

            SystemMessage(
                content=SYSTEM_PROMPT
            ),

            HumanMessage(
                content=question
            )
        ]


        intermediate_steps = []


        # máximo:
        # pregunta -> tool -> respuesta

        for step in range(3):


            print(
                f"\n===== STEP {step} ====="
            )


            response = self._llm.invoke(
                messages
            )


            print(
                "CONTENT:",
                response.content
            )

            print(
                "TOOLS:",
                response.tool_calls
            )


            messages.append(
                response
            )


            tool_calls = (
                response.tool_calls
                or []
            )


            # El modelo ya respondió

            if not tool_calls:


                return {

                    "output":
                        response.content,

                    "intermediate_steps":
                        intermediate_steps
                }



            # Ejecutar herramientas

            for call in tool_calls:


                name = call["name"]

                args = call.get(
                    "args",
                    {}
                )


                tool = self._tools[name]


                result = tool.invoke(
                    args
                )


                intermediate_steps.append(

                    (
                        ToolAction(
                            tool=name,
                            tool_input=args
                        ),

                        result
                    )

                )


                messages.append(

                    ToolMessage(

                        content=result,

                        tool_call_id=
                            call["id"],

                        name=name
                    )

                )


                # obligar respuesta final

                messages.append(

                    HumanMessage(

                        content=
                        """
Using the retrieved document information,
answer the original question now.

Do not use tools again.
Provide a concise medical answer.
Include the page number.
"""
                    )

                )



        return {

            "output":
                "Unable to generate final answer.",

            "intermediate_steps":
                intermediate_steps

        }




def build_agent():

    llm = get_llm()

    return ToolCallingAgent(
        llm
    )




def _primera_pagina_encontrada(
    intermediate_steps
):


    for action, observation in intermediate_steps:


        if action.tool == "buscar_en_documento":


            match = re.search(
                r"\(page (\d+)\)",
                observation
            )


            if match:

                return int(
                    match.group(1)
                )


    return None





def preguntar(
    agent_executor,
    pregunta: str
):


    result = agent_executor.invoke(
        {
            "input": pregunta
        }
    )


    pagina = _primera_pagina_encontrada(

        result.get(
            "intermediate_steps",
            []
        )

    )


    respuesta = result["output"]



    if agent_executor._looks_spanish(
        pregunta
    ):

        respuesta = agent_executor._translate(
            respuesta,
            "es"
        )


    return respuesta, pagina