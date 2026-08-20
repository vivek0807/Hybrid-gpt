import logging

from app.core.config import get_settings
from app.core.embedding_provider import EmbeddingProvider
from app.core.logging_config import setup_logging
from app.core.memory_chunker import MemoryChunker
from app.core.memory_loader import MemoryLoader
from app.core.memory_scanner import MemoryScanner
from app.core.vector_store import PostgresVectorStore


logger = logging.getLogger(__name__)


def main() -> None:
    settings = get_settings()
    setup_logging(settings.log_level)

    scanner = MemoryScanner(settings)
    loader = MemoryLoader()

    chunker = MemoryChunker(
        chunk_size=settings.memory_chunk_size,
        chunk_overlap=settings.memory_chunk_overlap,
    )

    embedding_provider = EmbeddingProvider(
        model_name=settings.embedding_model,
        device=settings.embedding_device,
        batch_size=settings.embedding_batch_size,
        embedding_dimension=settings.embedding_dimension,
    )

    vector_store = PostgresVectorStore()

    print("\n========================================")
    print("Scanning and loading memory")
    print("========================================")

    memory_files = scanner.scan()
    documents = loader.load_files(memory_files)
    chunks = chunker.chunk_documents(documents)

    print(f"Memory files: {len(memory_files)}")
    print(f"Documents: {len(documents)}")
    print(f"Chunks: {len(chunks)}")

    if not chunks:
        print("No chunks found. Nothing to store.")
        return

    print("\n========================================")
    print("Generating document embeddings")
    print("========================================")

    embedded_chunks = embedding_provider.embed_chunks(chunks)

    for embedded_chunk in embedded_chunks:
        if (
            embedded_chunk.embedding_dimension
            != settings.embedding_dimension
        ):
            raise RuntimeError(
                "Unexpected embedding dimension. "
                f"Expected={settings.embedding_dimension}, "
                f"Actual={embedded_chunk.embedding_dimension}"
            )

    print(f"Embedded chunks: {len(embedded_chunks)}")
    print(
        f"Embedding dimension: "
        f"{embedded_chunks[0].embedding_dimension}"
    )

    print("\n========================================")
    print("Upserting chunks into PostgreSQL")
    print("========================================")

    vector_store.upsert_chunks(embedded_chunks)

    row_count = vector_store.count()

    print(f"Rows in vector store: {row_count}")

    print("\n========================================")
    print("Testing duplicate-safe upsert")
    print("========================================")

    count_before = vector_store.count()

    vector_store.upsert_chunks(embedded_chunks)

    count_after = vector_store.count()

    print(f"Count before second upsert: {count_before}")
    print(f"Count after second upsert : {count_after}")

    if count_before != count_after:
        raise RuntimeError(
            "Duplicate-safe upsert test failed. "
            "Row count changed after re-ingestion."
        )

    print("Duplicate-safe upsert: SUCCESS")

    print("\n========================================")
    print("Testing semantic search")
    print("========================================")

    query = "What information do I have stored about myself?"

    query_embedding = embedding_provider.embed_query(query)

    if len(query_embedding) != settings.embedding_dimension:
        raise RuntimeError(
            "Unexpected query embedding dimension. "
            f"Expected={settings.embedding_dimension}, "
            f"Actual={len(query_embedding)}"
        )

    results = vector_store.search(
        query_embedding=query_embedding,
        limit=5,
    )

    print(f"Query: {query}")
    print(f"Results returned: {len(results)}")

    if not results:
        raise RuntimeError(
            "Semantic search returned no results"
        )

    for index, result in enumerate(results, start=1):
        print("\n----------------------------------------")
        print(f"Rank: {index}")
        print(f"Chunk ID: {result.chunk_id}")
        print(f"File: {result.file_name}")
        print(f"Chunk index: {result.chunk_index}")
        print(f"Distance: {result.distance:.6f}")
        print(f"Similarity: {result.similarity:.6f}")
        print("Content:")
        print(result.content)

    print("\n========================================")
    print("Vector store test completed successfully")
    print("========================================")


if __name__ == "__main__":
    main()