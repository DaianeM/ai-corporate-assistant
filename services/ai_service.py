import os

from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

from exceptions.ai_exceptions import AIServiceError
from schemas.ai_response import AIResponse

load_dotenv()


class AIService:

    SYSTEM_INSTRUCTION = (
       "Quando a pergunta envolver informações internas da empresa, "
        "responda exclusivamente com base no contexto documental fornecido. "
        "Não utilize conhecimento externo ou informações gerais para "
        "complementar a resposta. "
        "Não acrescente leis, prazos, exigências ou procedimentos que "
        "não estejam explicitamente presentes nos documentos. "
        "Se o contexto não contiver informações suficientes, "
        "informe que não encontrou essa informação na base de conhecimento. "
    )

    @staticmethod
    def _build_context(context: list[dict] | None) -> str:
        if not context:
            return "Nenhum documento relevante foi encontrado."

        return "\n\n".join(
            f"Fonte: {item['source']}\n"
            f"Conteúdo: {item['text']}"
            for item in context
        )

    @staticmethod
    def generate_response(
        history: list,
        user_message: str,
        context: list[dict] | None = None
    ) -> AIResponse:
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise AIServiceError("Gemini API key is not configured.")

        try:
            client = genai.Client(api_key=api_key)

            chat_history = [
                types.Content(
                    role="model" if message.role == "assistant" else "user",
                    parts=[types.Part(text=message.content)]
                )
                for message in history
            ]

            chat = client.chats.create(
                model="gemini-3.5-flash-lite",
                history=chat_history,
                config=types.GenerateContentConfig(
                    system_instruction=AIService.SYSTEM_INSTRUCTION,
                    response_mime_type="application/json",
                    response_schema=AIResponse
                )
            )

            formatted_context = AIService._build_context(context)

            prompt = (
                f"Pergunta do usuário:\n{user_message}\n\n"
                f"Contexto documental:\n{formatted_context}"
            )

            response = chat.send_message(prompt)

            if not response.parsed:
                raise AIServiceError(
                    "Gemini returned an invalid structured response."
                )

            return response.parsed

        except errors.APIError as error:
            raise AIServiceError(
                "Failed to communicate with Gemini."
            ) from error