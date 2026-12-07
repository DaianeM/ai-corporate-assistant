import re


def split_into_chunks(text: str) -> list[str]:
    paragraphs = [
        paragraph.strip()
        for paragraph in re.split(r"\n\s*\n", text.strip())
        if paragraph.strip()
    ]

    title = paragraphs[0]
    content_paragraphs = paragraphs[1:]

    chunks = [
        f"{title}\n\n{paragraph}"
        for paragraph in content_paragraphs
    ]

    return chunks
