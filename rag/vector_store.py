from uuid import uuid4
import os
from qdrant_client import QdrantClient, models
from qdrant_client.models import Filter, FieldCondition, MatchValue
from qdrant_client.http.exceptions import ApiException

from exceptions.ai_exceptions import RetrievalServiceError


class VectorStore:

    COLLECTION_NAME = "corporate_knowledge"
    VECTOR_SIZE = 768

    def __init__(self):
        qdrant_url = os.getenv(
            "QDRANT_URL",
            "http://localhost:6333"
        )

        self.client = QdrantClient(url=qdrant_url)

    def create_collection(self):
        collections = self.client.get_collections()

        collection_exists = any(
            collection.name == self.COLLECTION_NAME
            for collection in collections.collections
        )

        if collection_exists:
            return

        self.client.create_collection(
            collection_name=self.COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=self.VECTOR_SIZE,
                distance=models.Distance.COSINE
            )
        )

    def upsert_chunks(
        self,
        processed_chunks: list[dict],
        source: str
    ):
        points = []

        for item in processed_chunks:
            points.append(
                models.PointStruct(
                    id=str(uuid4()),
                    vector=item["embedding"],
                    payload={
                        "text": item["chunk"],
                        "source": source
                    }
                )
            )

        if not points:
            return

        self.client.upsert(
            collection_name=self.COLLECTION_NAME,
            points=points
        )

    def delete_by_source(self, source: str):
        self.client.delete(
            collection_name=self.COLLECTION_NAME,
            points_selector=Filter(
                must=[
                    FieldCondition(
                        key="source",
                        match=MatchValue(value=source)
                    )
                ]
            ),
            wait=True
        )

    def search(
        self,
        query_vector: list[float],
        limit: int = 3,
        score_threshold: float | None = None
    ) -> list[dict]:

        if len(query_vector) != self.VECTOR_SIZE:
            raise ValueError(
                f"Query vector must have {self.VECTOR_SIZE} dimensions."
            )

        if limit <= 0:
            raise ValueError("Limit must be greater than zero.")

        if (
            score_threshold is not None
            and not 0 <= score_threshold <= 1
        ):
            raise ValueError("Score threshold must be between 0 and 1.")

        try:
            response = self.client.query_points(
                collection_name=self.COLLECTION_NAME,
                query=query_vector,
                limit=limit,
                score_threshold=score_threshold,
                with_payload=True
            )
        except ApiException as error:
            raise RetrievalServiceError(
                "Failed to retrieve documents from Qdrant."
            ) from error

        return [
            {
                "id": str(point.id),
                "text": (point.payload or {}).get("text"),
                "source": (point.payload or {}).get("source"),
                "score": point.score
            }
            for point in response.points
        ]
