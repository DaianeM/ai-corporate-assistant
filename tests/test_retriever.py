from unittest.mock import MagicMock, patch
from rag.retriever import Retriever


@patch("rag.retriever.EmbeddingService.embed_query")
@patch("rag.retriever.VectorStore")
def test_retrieve_returns_relevant_chunks(
    mock_vector_store,
    mock_embed_query
):
    mock_embed_query.return_value = [0.1] * 768

    expected_results = [
        {
            "id": "chunk-1",
            "text": "Todo funcionário tem direito a 30 dias de férias.",
            "source": "politica_ferias.txt",
            "score": 0.92
        }
    ]

    vector_store = mock_vector_store.return_value
    vector_store.search.return_value = expected_results

    retriever = Retriever()

    results = retriever.retrieve(
        query="Quantos dias de férias um funcionário tem direito?"
    )

    mock_embed_query.assert_called_once_with(
        "Quantos dias de férias um funcionário tem direito?"
    )

    vector_store.search.assert_called_once_with(
        query_vector=[0.1] * 768,
        limit=3,
        score_threshold=0.70
    )

    assert results == expected_results


@patch("rag.retriever.EmbeddingService.embed_query")
@patch("rag.retriever.VectorStore")
def test_retrieve_passes_custom_search_parameters(
    mock_vector_store,
    mock_embed_query
):
    mock_embed_query.return_value = [0.2] * 768

    vector_store = mock_vector_store.return_value
    vector_store.search.return_value = []

    retriever = Retriever()

    retriever.retrieve(
        query="Qual é a antecedência para solicitar férias?",
        limit=5,
        score_threshold=0.7
    )

    vector_store.search.assert_called_once_with(
        query_vector=[0.2] * 768,
        limit=5,
        score_threshold=0.7
    )

def test_retriever_returns_empty_list_when_no_documents_are_found():
    mock_vector_store = MagicMock()
    mock_vector_store.search.return_value = []

    with patch(
        "rag.retriever.EmbeddingService.embed_query",
        return_value=[0.1] * 768
    ):
        from rag.retriever import Retriever

        retriever = Retriever()
        retriever.vector_store = mock_vector_store

        results = retriever.retrieve(
            query="Qual é a política de trabalho remoto?"
        )

    assert results == []
    mock_vector_store.search.assert_called_once()