from pathlib import Path
from rag.chunking import split_into_chunks


def load_document(file_path: str) -> str:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Document not found: {file_path}")

    return path.read_text(encoding="utf-8")


if __name__ == "__main__":
    document_text = load_document(
        "knowledge_base/politica_ferias.txt"
    )

    print(document_text)
    print("\n--- Document Analysis ---")
    print(f"Total characters: {len(document_text)}")
    print(f"Total lines: {len(document_text.splitlines())}")
    chunks = split_into_chunks(document_text)

    print("\n--- Generated Chunks ---")

    for index, chunk in enumerate(chunks):
        print(f"\nChunk {index + 1}:")
        print(chunk)
