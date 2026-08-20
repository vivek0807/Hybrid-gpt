from pathlib import Path

from app.core.memory_source_config import MemorySource, PROJECT_ROOT, load_memory_source_registry


def resolve_source_path(source: MemorySource, project_root: Path) -> Path:
    source_path = Path(source.path)

    if source_path.is_absolute():
        return source_path

    return project_root / source_path


def discover_files(project_root: Path | None = None) -> list[Path]:
    if project_root is None:
        project_root = PROJECT_ROOT

    registry = load_memory_source_registry()
    discovered_files: list[Path] = []

    for source in registry.sources:
        if not source.enabled:
            continue

        resolved_path = resolve_source_path(source, project_root)

        if source.type == "file":
            if _is_allowed_file(resolved_path, source.allowed_extensions):
                discovered_files.append(resolved_path)
            continue

        if source.type == "directory":
            if not resolved_path.exists():
                continue

            pattern = "**/*" if source.recursive else "*"

            for path in resolved_path.glob(pattern):
                if _is_allowed_file(path, source.allowed_extensions):
                    discovered_files.append(path)

    return discovered_files


def _is_allowed_file(path: Path, allowed_extensions: list[str]) -> bool:
    if not path.is_file():
        return False

    normalized_extensions = {
        extension.lower()
        for extension in allowed_extensions
    }

    return path.suffix.lower() in normalized_extensions