from unittest.mock import patch

import pytest

from services.ai_service import AIService
from exceptions.ai_exceptions import AIServiceError
from unittest.mock import MagicMock
from google.genai.errors import APIError
from schemas.ai_response import AIResponse



def test_generate_response_without_api_key():
    with patch.dict("os.environ", {"GEMINI_API_KEY": ""}):
        with pytest.raises(AIServiceError) as error:
            AIService.generate_response(
                history=[],
                user_message="O que é RAG?"
            )

    assert str(error.value) == "Gemini API key is not configured."

def test_generate_response_when_gemini_api_fails():
    mock_client = MagicMock()
    mock_chat = MagicMock()

    mock_client.chats.create.return_value = mock_chat

    mock_chat.send_message.side_effect = APIError(
        503,
        {"error": {"message": "Service unavailable"}}
    )

    with patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}):
        with patch(
            "services.ai_service.genai.Client",
            return_value=mock_client
        ):
            with pytest.raises(AIServiceError) as error:
                AIService.generate_response(
                    history=[],
                    user_message="O que é RAG?"
                )

    assert str(error.value) == "Failed to communicate with Gemini."
    assert isinstance(error.value.__cause__, APIError)

def test_generate_response_returns_structured_response():
    mock_client = MagicMock()
    mock_chat = MagicMock()
    mock_response = MagicMock()

    expected_response = AIResponse(
        answer="RAG combina recuperação de informações com geração de texto.",
        category="general"
    )

    mock_response.parsed = expected_response

    mock_client.chats.create.return_value = mock_chat
    mock_chat.send_message.return_value = mock_response

    with patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}):
        with patch(
            "services.ai_service.genai.Client",
            return_value=mock_client
        ):
            response = AIService.generate_response(
                history=[],
                user_message="O que é RAG?"
            )

    assert isinstance(response, AIResponse)
    assert response.answer == expected_response.answer
    assert response.category == "general"