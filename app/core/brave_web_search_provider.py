import logging

import httpx

from app.core.web_search_provider import (
    WebSearchProvider,
    WebSearchResult,
)


logger = logging.getLogger(__name__)


class BraveWebSearchProvider(WebSearchProvider):
    BASE_URL = (
        "https://api.search.brave.com/res/v1/llm/context"
    )

    def __init__(
        self,
        api_key: str,
        max_tokens: int = 4096,
        timeout_seconds: float = 20.0,
    ) -> None:
        if not api_key.strip():
            raise ValueError("Brave Search API key cannot be empty")

        if max_tokens <= 0:
            raise ValueError(
                "max_tokens must be greater than 0"
            )

        self.api_key = api_key
        self.max_tokens = max_tokens
        self.timeout_seconds = timeout_seconds

    def search(
        self,
        query: str,
        limit: int = 5,
    ) -> list[WebSearchResult]:
        if not query.strip():
            raise ValueError("query cannot be empty")

        if limit <= 0:
            raise ValueError("limit must be greater than 0")

        headers = {
            "Accept": "application/json",
            "X-Subscription-Token": self.api_key,
        }

        params = {
            "q": query,
            "count": limit,
            "maximum_number_of_tokens": self.max_tokens,
            "enable_source_metadata": "true",
        }

        logger.info(
            "Searching web using Brave. Query=%s limit=%d",
            query,
            limit,
        )

        with httpx.Client(
            timeout=self.timeout_seconds,
        ) as client:
            response = client.get(
                self.BASE_URL,
                headers=headers,
                params=params,
            )

            response.raise_for_status()

            data = response.json()

        generic_results = (
            data
            .get("grounding", {})
            .get("generic", [])
        )

        sources = data.get("sources", {})

        results: list[WebSearchResult] = []

        for item in generic_results[:limit]:
            url = item.get("url", "")
            title = item.get("title", "")
            snippets = item.get("snippets", [])

            source_metadata = sources.get(url, {})

            age = source_metadata.get("age", [])

            published_at = None

            if len(age) >= 4:
                published_at = age[3] or None
            elif len(age) >= 2:
                published_at = age[1] or None

            results.append(
                WebSearchResult(
                    title=title,
                    url=url,
                    content="\n".join(snippets),
                    source=source_metadata.get("hostname"),
                    published_at=published_at,
                )
            )

        logger.info(
            "Brave returned %d web result(s)",
            len(results),
        )

        return results