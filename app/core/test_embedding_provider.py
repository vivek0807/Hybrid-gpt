import logging

from app.core.config import get_settings
from app.core.embedding_provider import EmbeddingProvider
from app.core.logging_config import setup_logging
from app.core.memory_chunker import MemoryChunker
from app.core.memory_loader import MemoryLoader
from app.core.memory_scanner import MemoryScanner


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

    memory_files = scanner.scan()
    documents = loader.load_files(memory_files)
    chunks = chunker.chunk_documents(documents)

    embedding_provider = EmbeddingProvider(
        model_name=settings.embedding_model,
        device=settings.embedding_device,
        batch_size=settings.embedding_batch_size,
        embedding_dimension=settings.embedding_dimension,
    )

    embedded_chunks = embedding_provider.embed_chunks(chunks)

    print("\nGenerated document embeddings:")

    if not embedded_chunks:
        print("- No embeddings generated")
        return

    for embedded_chunk in embedded_chunks:
        chunk = embedded_chunk.chunk

        print("\n----------------------------------------")
        print(f"Chunk ID: {chunk.chunk_id}")
        print(f"File: {chunk.file_name}")
        print(
            f"Embedding dimension: "
            f"{embedded_chunk.embedding_dimension}"
        )
        print(
            "First 10 values:",
            embedded_chunk.embedding[:10],
        )

    print("\n========================================")
    print("Testing query embedding")
    print("========================================")

    query = "What information do I have stored about myself?"

    query_embedding = embedding_provider.embed_query(query)

    print(f"Query: {query}")
    print(f"Query embedding dimension: {len(query_embedding)}")
    print(
        "First 10 values:",
        query_embedding[:10],
    )

    if len(query_embedding) != settings.embedding_dimension:
        raise RuntimeError(
            "Query embedding dimension does not match configured "
            f"dimension. Expected={settings.embedding_dimension}, "
            f"Actual={len(query_embedding)}"
        )

    for embedded_chunk in embedded_chunks:
        if (
            embedded_chunk.embedding_dimension
            != settings.embedding_dimension
        ):
            raise RuntimeError(
                "Document embedding dimension does not match configured "
                f"dimension. Expected={settings.embedding_dimension}, "
                f"Actual={embedded_chunk.embedding_dimension}"
            )

    print("\n========================================")
    print("Embedding test completed successfully")
    print("========================================")


if __name__ == "__main__":
    main()