
import asyncio
from unittest.mock import AsyncMock, patch

from agents.response_graph import build_response_graph
from schemas.ai_response import AIResponse


def test_response_graph_generates_response():
    graph = build_response_graph()

    history = [
        type("Message", (), {"role": "user", "content": "Olá"})(),
        type("Message", (), {"role": "assistant", "content": "Como posso ajudar?"})()
    ]

    expected_response = AIResponse(
        answer="O período de férias é de 30 dias.",
        category="account_support"
    )

    with patch(
        "agents.response_graph.AIService.generate_response",
        new_callable=AsyncMock,
        return_value=expected_response
    ) as mock_generate:

        result = asyncio.run(
            graph.ainvoke({
                "history": history,
                "user_message": "Quantos dias de férias?"
            })
        )

    mock_generate.assert_awaited_once_with(
        history=history,
        user_message="Quantos dias de férias?"
    )

    assert result["response"] == expected_response
    assert "documents" not in result


def test_response_graph_generates_response_without_history():
    graph = build_response_graph()

    expected_response = AIResponse(
        answer="Não encontrei essa informação na base de conhecimento.",
        category="other"
    )

    with patch(
        "agents.response_graph.AIService.generate_response",
        new_callable=AsyncMock,
        return_value=expected_response
    ) as mock_generate:

        result = asyncio.run(
            graph.ainvoke({
                "history": [],
                "user_message": "Qual é a política de trabalho remoto?"
            })
        )

    mock_generate.assert_awaited_once_with(
        history=[],
        user_message="Qual é a política de trabalho remoto?"
    )

    assert result["response"] == expected_response
