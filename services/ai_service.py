import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.shared.exceptions import MCPError

from exceptions.ai_exceptions import AIServiceError
from schemas.ai_response import AIResponse

load_dotenv()


class AIService:

    SYSTEM_INSTRUCTION = (
        "Você é um assistente corporativo. "
        "Quando a pergunta envolver informações internas da empresa, "
        "políticas, procedimentos, regras ou documentos, utilize a ferramenta "
        "search_knowledge_base para consultar a base de conhecimento. "
        "Quando o usuário perguntar quais documentos ou fontes estão "
        "disponíveis, utilize list_knowledge_sources. "
        "Não responda perguntas factuais sobre informações internas sem "
        "consultar as ferramentas apropriadas. "
        "Baseie as respostas internas exclusivamente nas informações "
        "retornadas pelas ferramentas. "
        "Não invente informações, leis, prazos, exigências ou procedimentos. "
        "Se os resultados forem insuficientes, informe que não encontrou "
        "a informação na base de conhecimento. "
        "Para perguntas gerais que não dependam de informações internas, "
        "responda normalmente sem consultar a base de conhecimento."
    )

    @staticmethod
    async def generate_response(
        history: list,
        user_message: str
    ) -> AIResponse:

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise AIServiceError(
                "Gemini API key is not configured."
            )

        project_root = Path(__file__).resolve().parent.parent

        server_params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "mcp_server.server"],
            cwd=str(project_root),
            env=os.environ.copy()
        )

        chat_history = [
            types.Content(
                role="model" if message.role == "assistant" else "user",
                parts=[types.Part(text=message.content)]
            )
            for message in history
        ]

        try:
            async with genai.Client(api_key=api_key).aio as client:

                async with stdio_client(server_params) as (
                    read_stream,
                    write_stream
                ):

                    async with ClientSession(
                        read_stream,
                        write_stream
                    ) as session:

                        await session.initialize()

                        chat = client.chats.create(
                            model="gemini-3.5-flash-lite",
                            history=chat_history,
                            config=types.GenerateContentConfig(
                                system_instruction=AIService.SYSTEM_INSTRUCTION,
                                tools=[session],
                                automatic_function_calling=(
                                    types.AutomaticFunctionCallingConfig(
                                        disable=False,
                                        maximum_remote_calls=5
                                    )
                                ),
                                response_mime_type="application/json",
                                response_schema=AIResponse
                            )
                        )

                        response = await chat.send_message(
                            user_message
                        )


                        if not response.parsed:
                            raise AIServiceError(
                                "Gemini returned an invalid structured response."
                            )

                        return response.parsed

        except errors.APIError as error:
            raise AIServiceError(
                "Failed to communicate with Gemini."
            ) from error

        except (MCPError, OSError) as error:
            raise AIServiceError(
                "Failed to communicate with MCP server."
            ) from error

        except ExceptionGroup as error:

            if error.subgroup(errors.APIError):
                raise AIServiceError(
                    "Failed to communicate with Gemini."
                ) from error

            if error.subgroup((MCPError, OSError)):
                raise AIServiceError(
                    "Failed to communicate with MCP server."
                ) from error

            raise
