from unittest.mock import patch

from rag.ingestion import ingest_document


@patch("rag.ingestion.VectorStore")
@patch("rag.ingestion.process_document")
def test_ingest_document(mock_process_document, mock_vector_store):
    mock_process_document.return_value = [
        {
            "chunk": "Todo funcionário tem direito a 30 dias de férias.",
            "embedding": [0.1] * 768
        },
        {
            "chunk": "A aprovação deve ser realizada pelo gestor.",
            "embedding": [0.2] * 768
        }
    ]

    vector_store = mock_vector_store.return_value

    total_chunks = ingest_document(
        "knowledge_base/politica_ferias.txt"
    )

    mock_process_document.assert_called_once_with(
        "knowledge_base/politica_ferias.txt"
    )

    vector_store.create_collection.assert_called_once()

    vector_store.delete_by_source.assert_called_once_with(
    "politica_ferias.txt"
    )

    vector_store.upsert_chunks.assert_called_once_with(
        processed_chunks=mock_process_document.return_value,
        source="politica_ferias.txt"
    )

    assert total_chunks == 2


@patch("rag.ingestion.VectorStore")
@patch("rag.ingestion.process_document")
def test_ingest_empty_document(mock_process_document, mock_vector_store):
    mock_process_document.return_value = []

    vector_store = mock_vector_store.return_value

    total_chunks = ingest_document(
        "knowledge_base/empty.txt"
    )

    vector_store.create_collection.assert_called_once()

    vector_store.delete_by_source.assert_not_called()
    vector_store.upsert_chunks.assert_not_called()
    
    assert total_chunks == 0
