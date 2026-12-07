import os

from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

from exceptions.ai_exceptions import AIServiceError
from schemas.ai_response import AIResponse

load_dotenv()


class AIService:

    SYSTEM_INSTRUCTION = (
        "Você é um assistente corporativo. "
        "Responda em português, com linguagem profissional, "
        "clara e objetiva. "
        "Não invente informações."
    )

    @staticmethod
    def generate_response(
        history: list,
        user_message: str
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

            response = chat.send_message(user_message)

            if not response.parsed:
                raise AIServiceError(
                    "Gemini returned an invalid structured response."
                )

            return response.parsed

        except errors.APIError as error:
            raise AIServiceError(
                "Failed to communicate with Gemini."
            ) from error