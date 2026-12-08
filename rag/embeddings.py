import os

from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

from exceptions.ai_exceptions import AIServiceError


load_dotenv()


class EmbeddingService:

    MODEL = "gemini-embedding-001"
    OUTPUT_DIMENSIONALITY = 768

    @staticmethod
    def _get_client():
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise AIServiceError(
                "Gemini API key is not configured."
            )

        return genai.Client(api_key=api_key)

    @staticmethod
    def embed_documents(chunks: list[str]) -> list[list[float]]:
        if not chunks:
            return []

        try:
            client = EmbeddingService._get_client()

            response = client.models.embed_content(
                model=EmbeddingService.MODEL,
                contents=chunks,
                config=types.EmbedContentConfig(
                    task_type="RETRIEVAL_DOCUMENT",
                    output_dimensionality=(
                        EmbeddingService.OUTPUT_DIMENSIONALITY
                    )
                )
            )

            return [
                embedding.values
                for embedding in response.embeddings
            ]

        except errors.APIError as error:
            raise AIServiceError(
                "Failed to generate document embeddings."
            ) from error

    @staticmethod
    def embed_query(query: str) -> list[float]:
        if not query.strip():
            raise ValueError("Query cannot be empty.")

        try:
            client = EmbeddingService._get_client()

            response = client.models.embed_content(
                model=EmbeddingService.MODEL,
                contents=query,
                config=types.EmbedContentConfig(
                    task_type="RETRIEVAL_QUERY",
                    output_dimensionality=(
                        EmbeddingService.OUTPUT_DIMENSIONALITY
                    )
                )
            )

            return response.embeddings[0].values

        except errors.APIError as error:
            raise AIServiceError(
                "Failed to generate query embedding."
            ) from error
