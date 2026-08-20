from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class WebSearchResult:
    title: str
    url: str
    content: str
    source: str | None = None
    published_at: str | None = None


class WebSearchProvider(ABC):
    @abstractmethod
    def search(
        self,
        query: str,
        limit: int = 5,
    ) -> list[WebSearchResult]:
        raise NotImplementedError