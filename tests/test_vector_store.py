from unittest.mock import MagicMock, patch
from rag.vector_store import VectorStore



@patch("rag.vector_store.QdrantClient")
def test_create_collection(mock_qdrant_client):
    client = MagicMock()
    mock_qdrant_client.return_value = client

    client.get_collections.return_value.collections = []

    vector_store = VectorStore()
    vector_store.create_collection()

    client.create_collection.assert_called_once()

    call_args = client.create_collection.call_args

    assert call_args.kwargs["collection_name"] == "corporate_knowledge"
    assert call_args.kwargs["vectors_config"].size == 768


@patch("rag.vector_store.QdrantClient")
def test_does_not_create_existing_collection(mock_qdrant_client):
    client = MagicMock()
    mock_qdrant_client.return_value = client

    existing_collection = MagicMock()
    existing_collection.name = "corporate_knowledge"

    client.get_collections.return_value.collections = [
        existing_collection
    ]

    vector_store = VectorStore()
    vector_store.create_collection()

    client.create_collection.assert_not_called()


@patch("rag.vector_store.QdrantClient")
def test_qdrant_client_initialization(mock_qdrant_client):
    VectorStore()

    mock_qdrant_client.assert_called_once_with(
        url="http://localhost:6333"
    )


@patch("rag.vector_store.QdrantClient")
def test_upsert_chunks(mock_qdrant_client):
    client = MagicMock()
    mock_qdrant_client.return_value = client

    vector_store = VectorStore()

    processed_chunks = [
        {
            "chunk": "Todo funcionário tem direito a 30 dias de férias.",
            "embedding": [0.1] * 768
        },
        {
            "chunk": "A aprovação deve ser realizada pelo gestor.",
            "embedding": [0.2] * 768
        }
    ]

    vector_store.upsert_chunks(
        processed_chunks,
        source="politica_ferias.txt"
    )

    client.upsert.assert_called_once()

    call_args = client.upsert.call_args.kwargs

    assert call_args["collection_name"] == "corporate_knowledge"
    assert len(call_args["points"]) == 2

    first_point = call_args["points"][0]

    assert first_point.payload["text"] == (
        "Todo funcionário tem direito a 30 dias de férias."
    )
    assert first_point.payload["source"] == "politica_ferias.txt"
    assert len(first_point.vector) == 768


@patch("rag.vector_store.QdrantClient")
def test_upsert_empty_chunks(mock_qdrant_client):
    client = MagicMock()
    mock_qdrant_client.return_value = client

    vector_store = VectorStore()

    vector_store.upsert_chunks([], source="politica_ferias.txt")

    client.upsert.assert_not_called()


@patch("rag.vector_store.QdrantClient")
def test_search_returns_results(mock_qdrant_client):
    client = MagicMock()
    mock_qdrant_client.return_value = client

    point = MagicMock()
    point.id = "chunk-1"
    point.payload = {
        "text": "Todo funcionário tem direito a 30 dias de férias.",
        "source": "politica_ferias.txt"
    }
    point.score = 0.92

    client.query_points.return_value.points = [point]

    vector_store = VectorStore()

    results = vector_store.search(
        query_vector=[0.1] * 768
    )

    assert len(results) == 1
    assert results[0]["id"] == "chunk-1"
    assert results[0]["text"] == (
        "Todo funcionário tem direito a 30 dias de férias."
    )
    assert results[0]["source"] == "politica_ferias.txt"
    assert results[0]["score"] == 0.92


@patch("rag.vector_store.QdrantClient")
def test_search_uses_top_k_and_score_threshold(mock_qdrant_client):
    client = MagicMock()
    mock_qdrant_client.return_value = client

    client.query_points.return_value.points = []

    vector_store = VectorStore()

    vector_store.search(
        query_vector=[0.1] * 768,
        limit=5,
        score_threshold=0.7
    )

    call_args = client.query_points.call_args.kwargs

    assert call_args["limit"] == 5
    assert call_args["score_threshold"] == 0.7
    assert call_args["with_payload"] is True


@patch("rag.vector_store.QdrantClient")
def test_search_rejects_invalid_vector_dimensions(mock_qdrant_client):
    vector_store = VectorStore()

    try:
        vector_store.search(query_vector=[0.1] * 10)
        assert False, "Expected ValueError"
    except ValueError as error:
        assert "768 dimensions" in str(error)


def test_delete_by_source():
    store = VectorStore.__new__(VectorStore)
    store.client = MagicMock()

    store.delete_by_source("politica_ferias.txt")

    store.client.delete.assert_called_once()

    call_kwargs = store.client.delete.call_args.kwargs

    assert call_kwargs["collection_name"] == "corporate_knowledge"
    assert call_kwargs["wait"] is True

    source_filter = call_kwargs["points_selector"]

    assert source_filter.must[0].key == "source"
    assert source_filter.must[0].match.value == "politica_ferias.txt"