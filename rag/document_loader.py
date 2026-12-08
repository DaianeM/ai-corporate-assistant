from pathlib import Path

from rag.chunking import split_into_chunks
from rag.embeddings import EmbeddingService


def load_document(file_path: str) -> str:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Document not found: {file_path}")

    return path.read_text(encoding="utf-8-sig")


def process_document(file_path: str) -> list[dict]:
    document_text = load_document(file_path)

    chunks = split_into_chunks(document_text)
    embeddings = EmbeddingService.embed_documents(chunks)

    return [
        {
            "chunk": chunk,
            "embedding": embedding
        }
        for chunk, embedding in zip(chunks, embeddings)
    ]


if __name__ == "__main__":
    processed_chunks = process_document(
        "knowledge_base/politica_ferias.txt"
    )

    print("\n--- Document Processing ---")
    print(f"Total chunks: {len(processed_chunks)}")

    for index, item in enumerate(processed_chunks):
        print(f"\nChunk {index + 1}:")
        print(item["chunk"])
        print(f"Embedding dimensions: {len(item['embedding'])}")
