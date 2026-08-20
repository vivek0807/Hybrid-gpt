from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class MemorySource(BaseModel):
    name: str
    type: Literal["directory", "file"]
    path: str
    category: str
    allowed_extensions: list[str]
    recursive: bool = True
    enabled: bool = True


class MemorySourceRegistry(BaseModel):
    sources: list[MemorySource]


def load_memory_source_registry(
    config_path: str = "config/memory_sources.yaml",
) -> MemorySourceRegistry:
    path = Path(config_path)

    if not path.is_absolute():
        path = PROJECT_ROOT / path

    if not path.exists():
        raise FileNotFoundError(f"Memory source config not found: {path}")

    with path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file) or {}

    return MemorySourceRegistry(**data)