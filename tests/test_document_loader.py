from unittest.mock import patch

import pytest

from rag.document_loader import load_document, process_document


def test_load_document_reads_file(tmp_path):
    file_path = tmp_path / "document.txt"
    file_path.write_text("Política de férias", encoding="utf-8")

    result = load_document(str(file_path))

    assert result == "Política de férias"


def test_load_document_raises_error_when_file_does_not_exist():
    with pytest.raises(FileNotFoundError):
        load_document("knowledge_base/nonexistent.txt")


def test_process_document_generates_embeddings():
    chunks = [
        "Primeiro trecho",
        "Segundo trecho"
    ]

    embeddings = [
        [0.1] * 768,
        [0.2] * 768
    ]

    with (
        patch(
            "rag.document_loader.load_document",
            return_value="Conteúdo do documento"
        ),
        patch(
            "rag.document_loader.split_into_chunks",
            return_value=chunks
        ),
        patch(
            "rag.document_loader.EmbeddingService.embed_documents",
            return_value=embeddings
        )
    ):
        result = process_document("document.txt")

    assert len(result) == 2
    assert result[0]["chunk"] == "Primeiro trecho"
    assert result[0]["embedding"] == embeddings[0]
    assert result[1]["chunk"] == "Segundo trecho"
    assert result[1]["embedding"] == embeddings[1]


def test_process_document_returns_empty_list_when_no_chunks():
    with (
        patch(
            "rag.document_loader.load_document",
            return_value=""
        ),
        patch(
            "rag.document_loader.split_into_chunks",
            return_value=[]
        ),
        patch(
            "rag.document_loader.EmbeddingService.embed_documents",
            return_value=[]
        ) as mock_embed
    ):
        result = process_document("document.txt")

    assert result == []
    mock_embed.assert_called_once_with([])

def test_load_document_removes_utf8_bom(tmp_path):
    file_path = tmp_path / "document.txt"
    file_path.write_text(
        "\ufeffPOLÍTICA DE FÉRIAS",
        encoding="utf-8"
    )

    content = load_document(str(file_path))

    assert content == "POLÍTICA DE FÉRIAS"
    assert not content.startswith("\ufeff")