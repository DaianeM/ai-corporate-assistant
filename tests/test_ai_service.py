
import asyncio
from contextlib import asynccontextmanager
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from google.genai.errors import APIError

from exceptions.ai_exceptions import AIServiceError
from schemas.ai_response import AIResponse
from services.ai_service import AIService


def test_generate_response_without_api_key():
    with patch.dict("os.environ", {"GEMINI_API_KEY": ""}):
        with pytest.raises(AIServiceError) as error:
            asyncio.run(
                AIService.generate_response(
                    history=[],
                    user_message="O que é RAG?"
                )
            )

    assert str(error.value) == "Gemini API key is not configured."


def create_mocks(response):
    mock_client = MagicMock()
    mock_async_client = MagicMock()
    mock_session = MagicMock()
    mock_chat = MagicMock()

    mock_client.aio = mock_async_client

    mock_async_client.__aenter__ = AsyncMock(
        return_value=mock_async_client
    )
    mock_async_client.__aexit__ = AsyncMock(return_value=None)

    mock_async_client.chats.create.return_value = mock_chat
    mock_chat.send_message = AsyncMock(return_value=response)

    mock_session.initialize = AsyncMock()
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=None)

    @asynccontextmanager
    async def mock_stdio_client(*args, **kwargs):
        yield MagicMock(), MagicMock()

    return (
        mock_client,
        mock_async_client,
        mock_session,
        mock_stdio_client,
        mock_chat
    )


def test_generate_response_when_gemini_api_fails():
    mock_response = MagicMock()

    (
        mock_client,
        _,
        mock_session,
        mock_stdio,
        mock_chat
    ) = create_mocks(mock_response)

    mock_chat.send_message.side_effect = APIError(
        503,
        {"error": {"message": "Service unavailable"}}
    )

    with patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}):
        with patch("services.ai_service.genai.Client", return_value=mock_client):
            with patch("services.ai_service.stdio_client", mock_stdio):
                with patch("services.ai_service.ClientSession", return_value=mock_session):
                    with pytest.raises(AIServiceError) as error:
                        asyncio.run(
                            AIService.generate_response(
                                history=[],
                                user_message="O que é RAG?"
                            )
                        )

    assert str(error.value) == "Failed to communicate with Gemini."
    assert isinstance(error.value.__cause__, APIError)


def test_generate_response_returns_structured_response():
    expected_response = AIResponse(
        answer="RAG combina recuperação de informações com geração de texto.",
        category="general"
    )

    mock_response = MagicMock()
    mock_response.parsed = expected_response

    (
        mock_client,
        mock_async_client,
        mock_session,
        mock_stdio,
        mock_chat
    ) = create_mocks(mock_response)

    with patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}):
        with patch("services.ai_service.genai.Client", return_value=mock_client):
            with patch("services.ai_service.stdio_client", mock_stdio):
                with patch("services.ai_service.ClientSession", return_value=mock_session):
                    response = asyncio.run(
                        AIService.generate_response(
                            history=[],
                            user_message="O que é RAG?"
                        )
                    )

    assert isinstance(response, AIResponse)
    assert response.answer == expected_response.answer
    assert response.category == "general"

    mock_session.initialize.assert_awaited_once()
    mock_async_client.chats.create.assert_called_once()
    mock_chat.send_message.assert_awaited_once_with("O que é RAG?")


def test_generate_response_sends_history_and_mcp_tools_to_gemini():
    mock_response = MagicMock()
    mock_response.parsed = AIResponse(
        answer="O funcionário tem direito a 30 dias de férias.",
        category="account_support"
    )

    (
        mock_client,
        mock_async_client,
        mock_session,
        mock_stdio,
        mock_chat
    ) = create_mocks(mock_response)

    history = [
        MagicMock(role="user", content="Olá"),
        MagicMock(role="assistant", content="Como posso ajudar?")
    ]

    with patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}):
        with patch("services.ai_service.genai.Client", return_value=mock_client):
            with patch("services.ai_service.stdio_client", mock_stdio):
                with patch("services.ai_service.ClientSession", return_value=mock_session):
                    asyncio.run(
                        AIService.generate_response(
                            history=history,
                            user_message="Quantos dias de férias tenho direito?"
                        )
                    )

    call_args = mock_async_client.chats.create.call_args

    assert call_args.kwargs["model"] == "gemini-3.5-flash-lite"
    sent_history = call_args.kwargs["history"]

    assert [message.role for message in sent_history] == [
        "user",
        "model"
    ]

    assert [
        message.parts[0].text
        for message in sent_history
    ] == [
        "Olá",
        "Como posso ajudar?"
    ]
    assert call_args.kwargs["config"].tools == [mock_session]

    mock_chat.send_message.assert_awaited_once_with(
        "Quantos dias de férias tenho direito?"
    )
