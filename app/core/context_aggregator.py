# COMBINE THE DATA FROM WEB AND LOCAL LLM
#Query
#  ↓
#LOCAL_RAG → RetrievedMemory[]
#  ↓
#WEB_SEARCH → WebSearchResult[]
 # ↓
#ContextAggregator
 # ↓
#AggregatedContext
from dataclasses import dataclass
from collections.abc import Sequence

from app.core.retrival_service import RetrievedMemory
from app.core.web_search_provider import WebSearchResult


@dataclass(frozen=True)
class AggregatedContext:
    local_memories: list[RetrievedMemory]
    web_results: list[WebSearchResult]

    @property
    def has_local_context(self) -> bool:
        return bool(self.local_memories)

    @property
    def has_web_context(self) -> bool:
        return bool(self.web_results)

    @property
    def is_empty(self) -> bool:
        return not self.local_memories and not self.web_results


class ContextAggregator:
    def aggregate(
        self,
        local_memories: Sequence[RetrievedMemory] | None = None,
        web_results: Sequence[WebSearchResult] | None = None,
    ) -> AggregatedContext:
        return AggregatedContext(
            local_memories=list(local_memories or []),
            web_results=list(web_results or []),
        )