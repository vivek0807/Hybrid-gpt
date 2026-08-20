from dataclasses import dataclass
from pathlib import Path
## This gives us a structured representation instead of passing raw strings everywhere.

@dataclass(frozen=True)
class MemoryDocument:
    source: Path
    content: str
    file_name: str
    file_extension: str
    size_bytes: int