import logging
from pathlib import Path

from app.core.config import AppSettings


logger = logging.getLogger(__name__)
##Reads memory configuration from .env
#Resolves relative paths against the project root
#Supports nested directories using rglob
#Filters files by extension
#Logs warnings instead of crashing when the directory is missing
#Returns a reusable list of Path objects

class MemoryScanner:
    def __init__(
        self,
        settings: AppSettings,
        project_root: Path | None = None,
    ) -> None:
        self.settings = settings

        self.project_root = (
            project_root
            if project_root is not None
            else Path(__file__).resolve().parents[2]
        )

    def get_memory_path(self) -> Path:
        configured_path = Path(self.settings.memory_path)

        if configured_path.is_absolute():
            return configured_path.resolve()

        return (self.project_root / configured_path).resolve()

    def scan(self) -> list[Path]:
        if not self.settings.memory_enabled:
            logger.info("Memory scanning is disabled")
            return []

        memory_path = self.get_memory_path()

        logger.info("Scanning memory directory: %s", memory_path)

        if not memory_path.exists():
            logger.warning(
                "Memory directory does not exist: %s",
                memory_path,
            )
            return []

        if not memory_path.is_dir():
            logger.error(
                "Configured memory path is not a directory: %s",
                memory_path,
            )
            return []

        allowed_extensions = self.settings.allowed_memory_extensions

        memory_files = [
            file_path
            for file_path in memory_path.rglob("*")
            if file_path.is_file()
            and file_path.suffix.lower() in allowed_extensions
        ]

        memory_files.sort()

        logger.info(
            "Memory scan completed. Found %d supported file(s)",
            len(memory_files),
        )

        for memory_file in memory_files:
            logger.debug("Discovered memory file: %s", memory_file)

        return memory_files