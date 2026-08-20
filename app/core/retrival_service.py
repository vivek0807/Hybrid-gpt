from dataclasses import dataclass

from app.core.embedding_provider import EmbeddingProvider
from app.core.vector_store import PostgresVectorStore

# Layer between chat input and memory retrieval
@dataclass(frozen=True)
class RetrievedMemory:
    content: str
    source_path: str
    file_name: str
    chunk_index: int
    similarity: float


class RetrievalService:
    def __init__(
        self,
        embedding_provider: EmbeddingProvider,
        vector_store: PostgresVectorStore,
    ) -> None:
        self.embedding_provider = embedding_provider
        self.vector_store = vector_store

    def retrieve(
            self,
            query: str,
            limit: int = 5,
            min_similarity: float = 0.45,
    ) -> list[RetrievedMemory]:
        if not query.strip():
            raise ValueError("query cannot be empty")

        if limit <= 0:
            raise ValueError("limit must be greater than 0")

        query_embedding = self.embedding_provider.embed_query(query)

        results = self.vector_store.search(
            query_embedding=query_embedding,
            limit=limit,
        )

        return [
            RetrievedMemory(
                content=result.content,
                source_path=result.source_path,
                file_name=result.file_name,
                chunk_index=result.chunk_index,
                similarity=result.similarity,
            )
            for result in results
            if result.similarity >= min_similarity
        ]