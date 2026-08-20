from app.core.config import get_settings
from app.core.logging_config import setup_logging
from app.core.memory_chunker import MemoryChunker
from app.core.memory_loader import MemoryLoader
from app.core.memory_scanner import MemoryScanner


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

    print("\nGenerated memory chunks:")

    if not chunks:
        print("- No chunks generated")
        return

    for chunk in chunks:
        print("\n----------------------------------------")
        print(f"Chunk ID: {chunk.chunk_id}")
        print(f"File: {chunk.file_name}")
        print(f"Index: {chunk.chunk_index}")
        print(f"Characters: {chunk.character_count}")
        print("Content:")
        print(chunk.content)


if __name__ == "__main__":
    main()