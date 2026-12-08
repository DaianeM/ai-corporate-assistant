from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from rag.embeddings import EmbeddingService


def create_mock_client():
    client = MagicMock()

    client.models.embed_content.return_value = SimpleNamespace(
        embeddings=[
            SimpleNamespace(values=[0.1] * 768)
        ]
    )

    return client


def test_embed_documents_returns_vectors():
    client = create_mock_client()

    with patch.object(
        EmbeddingService,
        "_get_client",
        return_value=client
    ):
        vectors = EmbeddingService.embed_documents(
            ["Política de férias"]
        )

    assert len(vectors) == 1
    assert len(vectors[0]) == 768


def test_embed_documents_uses_retrieval_document():
    client = create_mock_client()

    with patch.object(
        EmbeddingService,
        "_get_client",
        return_value=client
    ):
        EmbeddingService.embed_documents(["Política de férias"])

    config = client.models.embed_content.call_args.kwargs["config"]

    assert config.task_type == "RETRIEVAL_DOCUMENT"
    assert config.output_dimensionality == 768


def test_embed_documents_returns_empty_list_for_empty_input():
    with patch.object(
        EmbeddingService,
        "_get_client"
    ) as mock_get_client:
        result = EmbeddingService.embed_documents([])

    assert result == []
    mock_get_client.assert_not_called()


def test_embed_query_returns_vector():
    client = create_mock_client()

    with patch.object(
        EmbeddingService,
        "_get_client",
        return_value=client
    ):
        vector = EmbeddingService.embed_query(
            "Quantos dias de férias?"
        )

    assert len(vector) == 768


def test_embed_query_uses_retrieval_query():
    client = create_mock_client()

    with patch.object(
        EmbeddingService,
        "_get_client",
        return_value=client
    ):
        EmbeddingService.embed_query("Quantos dias de férias?")

    config = client.models.embed_content.call_args.kwargs["config"]

    assert config.task_type == "RETRIEVAL_QUERY"
    assert config.output_dimensionality == 768


def test_embed_query_rejects_empty_query():
    with pytest.raises(ValueError, match="Query cannot be empty"):
        EmbeddingService.embed_query("   ")
