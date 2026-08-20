from dataclasses import dataclass

from app.core.memory_chunk import MemoryChunk


@dataclass(frozen=True)
class EmbeddedMemoryChunk:
    chunk: MemoryChunk
    embedding: list[float]

    @property
    def embedding_dimension(self) -> int:
        return len(self.embedding)