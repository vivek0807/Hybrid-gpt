from app.core.config import get_settings
from app.core.embedding_provider import EmbeddingProvider
from app.core.logging_config import setup_logging
from app.core.retrival_service import RetrievalService
from app.core.vector_store import PostgresVectorStore


def main() -> None:
    settings = get_settings()
    setup_logging(settings.log_level)

    embedding_provider = EmbeddingProvider(
        model_name=settings.embedding_model,
        device=settings.embedding_device,
        batch_size=settings.embedding_batch_size,
        embedding_dimension=settings.embedding_dimension,
    )

    vector_store = PostgresVectorStore()

    retrieval_service = RetrievalService(
        embedding_provider=embedding_provider,
        vector_store=vector_store,
    )

    query = "What information do I have stored about myself?"

    print("\n========================================")
    print("Testing retrieval service")
    print("========================================")

    print(f"Query: {query}")

    memories = retrieval_service.retrieve(
        query=query,
        limit=5,
    )

    print(f"Results returned: {len(memories)}")

    if not memories:
        raise RuntimeError(
            "Retrieval service returned no memory results"
        )

    for index, memory in enumerate(memories, start=1):
        print("\n----------------------------------------")
        print(f"Rank: {index}")
        print(f"File: {memory.file_name}")
        print(f"Source: {memory.source_path}")
        print(f"Chunk index: {memory.chunk_index}")
        print(f"Similarity: {memory.similarity:.6f}")
        print("Content:")
        print(memory.content)

    print("\n========================================")
    print("Retrieval service test completed successfully")
    print("========================================")


if __name__ == "__main__":
    main()