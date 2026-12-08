from pathlib import Path

from rag.document_loader import process_document
from rag.vector_store import VectorStore


def ingest_document(file_path: str) -> int:
    processed_chunks = process_document(file_path)

    vector_store = VectorStore()
    vector_store.create_collection()

    source = Path(file_path).name

    if processed_chunks:
        vector_store.delete_by_source(source)

        vector_store.upsert_chunks(
            processed_chunks=processed_chunks,
            source=source
        )

    return len(processed_chunks)
