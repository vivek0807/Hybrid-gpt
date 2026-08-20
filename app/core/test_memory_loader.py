from app.core.config import get_settings
from app.core.logging_config import setup_logging
from app.core.memory_loader import MemoryLoader
from app.core.memory_scanner import MemoryScanner


def main() -> None:
    settings = get_settings()
    setup_logging(settings.log_level)

    scanner = MemoryScanner(settings)
    loader = MemoryLoader()

    memory_files = scanner.scan()
    documents = loader.load_files(memory_files)

    print("\nLoaded memory documents:")

    if not documents:
        print("- No documents loaded")
        return

    for document in documents:
        preview = document.content[:200].replace("\n", " ")

        print(f"\nFile: {document.file_name}")
        print(f"Path: {document.source}")
        print(f"Extension: {document.file_extension}")
        print(f"Size: {document.size_bytes} bytes")
        print(f"Preview: {preview}")


if __name__ == "__main__":
    main()