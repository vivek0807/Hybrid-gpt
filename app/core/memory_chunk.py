from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class MemoryChunk:
    chunk_id: str
    source: Path
    file_name: str
    chunk_index: int
    content: str
    character_count: int