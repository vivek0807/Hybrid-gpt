import logging
from pathlib import Path

from app.core.memory_document import MemoryDocument


logger = logging.getLogger(__name__)


class MemoryLoader:
    def load_file(self, file_path: Path) -> MemoryDocument | None:
        """
        Read one memory file and return it as a MemoryDocument.

        Returns None if the file cannot be read or contains only whitespace.
        """

        try:
            content = file_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            logger.exception(
                "Memory file is not valid UTF-8: %s",
                file_path,
            )
            return None
        except OSError:
            logger.exception(
                "Failed to read memory file: %s",
                file_path,
            )
            return None

        if not content.strip():
            logger.warning(
                "Skipping empty memory file: %s",
                file_path,
            )
            return None

        document = MemoryDocument(
            source=file_path.resolve(),
            content=content,
            file_name=file_path.name,
            file_extension=file_path.suffix.lower(),
            size_bytes=file_path.stat().st_size,
        )

        logger.info(
            "Loaded memory file: %s (%d bytes)",
            document.file_name,
            document.size_bytes,
        )

        return document

    def load_files(
        self,
        file_paths: list[Path],
    ) -> list[MemoryDocument]:
        """
        Load multiple memory files.
        """

        documents: list[MemoryDocument] = []

        for file_path in file_paths:
            document = self.load_file(file_path)

            if document is not None:
                documents.append(document)

        logger.info(
            "Memory loading completed. Loaded %d document(s)",
            len(documents),
        )

        return documents