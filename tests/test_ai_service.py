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


def test_build_context_with_retrieved_documents():
    context = [
        {
            "source": "politica_ferias.txt",
            "text": "Todo funcionário tem direito a 30 dias de férias."
        },
        {
            "source": "politica_ferias.txt",
            "text": "A solicitação exige antecedência mínima de 30 dias."
        }
    ]

    result = AIService._build_context(context)

    assert "Fonte: politica_ferias.txt" in result
    assert "Todo funcionário tem direito a 30 dias de férias." in result
    assert "A solicitação exige antecedência mínima de 30 dias." in result


def test_build_context_without_retrieved_documents():
    result = AIService._build_context([])

    assert result == "Nenhum documento relevante foi encontrado."


def test_generate_response_sends_retrieved_context_to_gemini():
    mock_client = MagicMock()
    mock_chat = MagicMock()
    mock_response = MagicMock()

    mock_response.parsed = AIResponse(
        answer="O funcionário tem direito a 30 dias de férias.",
        category="general"
    )

    mock_client.chats.create.return_value = mock_chat
    mock_chat.send_message.return_value = mock_response

    context = [
        {
            "source": "politica_ferias.txt",
            "text": "Todo funcionário tem direito a 30 dias de férias."
        }
    ]

    with patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}):
        with patch(
            "services.ai_service.genai.Client",
            return_value=mock_client
        ):
            AIService.generate_response(
                history=[],
                user_message="Quantos dias de férias tenho direito?",
                context=context
            )

    sent_prompt = mock_chat.send_message.call_args.args[0]

    assert "Quantos dias de férias tenho direito?" in sent_prompt
    assert "Todo funcionário tem direito a 30 dias de férias." in sent_prompt
    assert "politica_ferias.txt" in sent_prompt