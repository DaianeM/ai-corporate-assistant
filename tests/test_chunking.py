
import pytest

from rag.chunking import split_into_chunks, split_long_sentence


def test_empty_text_returns_empty_list():
    assert split_into_chunks("") == []


def test_chunks_respect_maximum_size():
    text = (
        "A primeira sentença apresenta informações importantes. "
        "A segunda sentença complementa essas informações."
    )

    chunks = split_into_chunks(
        text,
        chunk_size=60,
        chunk_overlap=0
    )

    assert all(len(chunk) <= 60 for chunk in chunks)


def test_long_sentence_is_split():
    sentence = (
        "A solicitação de férias deve ser realizada "
        "com antecedência mínima de 30 dias."
    )

    chunks = split_long_sentence(sentence, chunk_size=30)

    assert len(chunks) > 1
    assert all(len(chunk) <= 30 for chunk in chunks)


def test_long_sentence_is_split_by_main_function():
    text = (
        "A solicitação de férias deve ser realizada "
        "com antecedência mínima de 30 dias."
    )

    chunks = split_into_chunks(
        text,
        chunk_size=30,
        chunk_overlap=5
    )

    assert len(chunks) > 1
    assert all(len(chunk) <= 30 for chunk in chunks)


def test_overlap_reuses_previous_words():
    text = (
        "Todo funcionário tem direito a férias. "
        "O período padrão é de 30 dias. "
        "A solicitação exige antecedência mínima. "
        "O gestor responsável deve aprovar o pedido."
    )

    chunks = split_into_chunks(
        text,
        chunk_size=100,
        chunk_overlap=20
    )

    assert chunks[0][-20:] == chunks[1][:20]


def test_invalid_chunk_size_raises_error():
    with pytest.raises(ValueError):
        split_into_chunks("Texto de teste", chunk_size=0)


def test_invalid_overlap_raises_error():
    with pytest.raises(ValueError):
        split_into_chunks(
            "Texto de teste",
            chunk_size=30,
            chunk_overlap=30
        )


def test_oversized_word_raises_error():
    text = "superextraordinariamentecomprida"

    with pytest.raises(ValueError, match="Word exceeds chunk_size"):
        split_into_chunks(
            text,
            chunk_size=30,
            chunk_overlap=5
        )
