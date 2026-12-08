from rag.embeddings import EmbeddingService
from rag.vector_store import VectorStore


class Retriever:

    def __init__(self):
        self.vector_store = VectorStore()

    def retrieve(
        self,
        query: str,
        limit: int = 3,
        score_threshold: float | None = 0.70
    ) -> list[dict]:

        query_vector = EmbeddingService.embed_query(query)

        return self.vector_store.search(
            query_vector=query_vector,
            limit=limit,
            score_threshold=score_threshold
        )
