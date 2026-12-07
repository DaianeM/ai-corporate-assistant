
import re


def split_long_sentence(sentence: str, chunk_size: int) -> list[str]:
    words = sentence.split()

    chunks = []
    current_chunk = ""

    for word in words:
        if len(word) > chunk_size:
            raise ValueError(
                f"Word exceeds chunk_size: '{word}' "
                f"({len(word)} characters)"
            )

        candidate = f"{current_chunk} {word}".strip()

        if len(candidate) <= chunk_size:
            current_chunk = candidate
        else:
            if current_chunk:
                chunks.append(current_chunk)

            current_chunk = word

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


def get_overlap(text: str, chunk_overlap: int) -> str:
    words = text.split()
    overlap_words = []

    for word in reversed(words):
        candidate = " ".join([word] + overlap_words)

        if len(candidate) <= chunk_overlap:
            overlap_words.insert(0, word)
        else:
            break

    return " ".join(overlap_words)


def split_into_chunks(
    text: str,
    chunk_size: int = 100,
    chunk_overlap: int = 20
) -> list[str]:

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError(
            "chunk_overlap must be non-negative "
            "and smaller than chunk_size"
        )

    paragraphs = [
        paragraph.strip()
        for paragraph in re.split(r"\n\s*\n", text.strip())
        if paragraph.strip()
    ]

    if not paragraphs:
        return []

    chunks = []

    for paragraph in paragraphs:
        sentences = re.split(r"(?<=[.!?])\s+", paragraph)
        processed_sentences = []

        for sentence in sentences:
            if len(sentence) > chunk_size:
                processed_sentences.extend(
                    split_long_sentence(sentence, chunk_size)
                )
            else:
                processed_sentences.append(sentence)

        current_chunk = []

        for sentence in processed_sentences:
            candidate = " ".join(current_chunk + [sentence])

            if len(candidate) <= chunk_size:
                current_chunk.append(sentence)
            else:
                if current_chunk:
                    chunks.append(" ".join(current_chunk))

                previous_text = " ".join(current_chunk)

                overlap_limit = min(
                    chunk_overlap,
                    chunk_size - len(sentence) - 1
                )

                overlap_text = get_overlap(
                    previous_text,
                    max(0, overlap_limit)
                )

                current_chunk = [overlap_text] if overlap_text else []
                current_chunk.append(sentence)

        if current_chunk:
            chunks.append(" ".join(current_chunk))

    return chunks
