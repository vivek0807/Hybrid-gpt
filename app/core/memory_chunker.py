import hashlib
import logging

from app.core.memory_chunk import MemoryChunk
from app.core.memory_document import MemoryDocument


logger = logging.getLogger(__name__)


class MemoryChunker:
    def __init__(
        self,
        chunk_size: int = 500,
        chunk_overlap: int = 100,
    ) -> None:
        if chunk_size <= 0:
            raise ValueError("chunk_size must be greater than 0")

        if chunk_overlap < 0:
            raise ValueError("chunk_overlap cannot be negative")

        if chunk_overlap >= chunk_size:
            raise ValueError(
                "chunk_overlap must be smaller than chunk_size"
            )

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_documents(
        self,
        documents: list[MemoryDocument],
    ) -> list[MemoryChunk]:
        chunks: list[MemoryChunk] = []

        for document in documents:
            document_chunks = self.chunk_document(document)
            chunks.extend(document_chunks)

        logger.info(
            "Memory chunking completed. Created %d chunk(s)",
            len(chunks),
        )

        return chunks

    def chunk_document(
        self,
        document: MemoryDocument,
    ) -> list[MemoryChunk]:
        content = document.content.strip()

        if not content:
            logger.warning(
                "Cannot chunk empty document: %s",
                document.file_name,
            )
            return []

        text_chunks = self._split_text(content)
        memory_chunks: list[MemoryChunk] = []

        for chunk_index, chunk_content in enumerate(text_chunks):
            chunk_id = self._create_chunk_id(
                source=str(document.source),
                chunk_index=chunk_index,
                content=chunk_content,
            )

            memory_chunks.append(
                MemoryChunk(
                    chunk_id=chunk_id,
                    source=document.source,
                    file_name=document.file_name,
                    chunk_index=chunk_index,
                    content=chunk_content,
                    character_count=len(chunk_content),
                )
            )

        logger.info(
            "Chunked %s into %d chunk(s)",
            document.file_name,
            len(memory_chunks),
        )

        return memory_chunks

    def _split_text(self, text: str) -> list[str]:
        paragraphs = [
            paragraph.strip()
            for paragraph in text.split("\n\n")
            if paragraph.strip()
        ]

        chunks: list[str] = []
        current_chunk = ""

        for paragraph in paragraphs:
            candidate = (
                paragraph
                if not current_chunk
                else f"{current_chunk}\n\n{paragraph}"
            )

            if len(candidate) <= self.chunk_size:
                current_chunk = candidate
                continue

            if current_chunk:
                chunks.append(current_chunk)

                overlap_text = self._get_overlap_text(current_chunk)
                current_chunk = (
                    f"{overlap_text}\n\n{paragraph}"
                    if overlap_text
                    else paragraph
                )
            else:
                chunks.extend(self._split_large_paragraph(paragraph))
                current_chunk = ""

            while len(current_chunk) > self.chunk_size:
                chunks.append(current_chunk[:self.chunk_size])

                start_index = self.chunk_size - self.chunk_overlap
                current_chunk = current_chunk[start_index:]

        if current_chunk:
            chunks.append(current_chunk)

        return chunks

    def _split_large_paragraph(self, paragraph: str) -> list[str]:
        chunks: list[str] = []
        remaining_text = paragraph.strip()

        while remaining_text:
            if len(remaining_text) <= self.chunk_size:
                chunks.append(remaining_text)
                break

            split_index = remaining_text.rfind(
                " ",
                0,
                self.chunk_size + 1,
            )

            if split_index == -1:
                split_index = self.chunk_size

            chunk = remaining_text[:split_index].strip()

            if chunk:
                chunks.append(chunk)

            overlap_text = self._get_overlap_text(chunk)
            remaining_text = remaining_text[split_index:].strip()

            if overlap_text:
                remaining_text = f"{overlap_text} {remaining_text}"

        return chunks

    @staticmethod
    def _create_chunk_id(
        source: str,
        chunk_index: int,
        content: str,
    ) -> str:
        raw_value = f"{source}:{chunk_index}:{content}"
        return hashlib.sha256(
            raw_value.encode("utf-8")
        ).hexdigest()


    def _get_overlap_text(self, text: str) -> str:
        if self.chunk_overlap == 0:
            return ""

        overlap_text = text[-self.chunk_overlap:]

        if len(text) <= self.chunk_overlap:
            return overlap_text

        first_whitespace_index = overlap_text.find(" ")

        if first_whitespace_index != -1:
            overlap_text = overlap_text[first_whitespace_index + 1:]

        return overlap_text.strip()