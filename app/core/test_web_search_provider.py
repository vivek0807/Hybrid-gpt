from app.core.brave_web_search_provider import (
    BraveWebSearchProvider,
)
from app.core.config import get_settings
from app.core.logging_config import setup_logging


def main() -> None:
    settings = get_settings()
    setup_logging(settings.log_level)

    provider = BraveWebSearchProvider(
        api_key=settings.brave_search_api_key,
        max_tokens=settings.web_search_max_tokens,
    )

    query = "latest PostgreSQL pgvector developments"

    results = provider.search(
        query=query,
        limit=settings.web_search_max_results,
    )

    print("\n========================================")
    print("Web search results")
    print("========================================")

    for index, result in enumerate(results, start=1):
        print("\n----------------------------------------")
        print(f"Rank: {index}")
        print(f"Title: {result.title}")
        print(f"URL: {result.url}")
        print(f"Source: {result.source}")
        print(f"Published: {result.published_at}")
        print("Content:")
        print(result.content[:1000])

    if not results:
        raise RuntimeError(
            "Web search returned no results"
        )

    print("\n========================================")
    print("Web search provider test completed successfully")
    print("========================================")


if __name__ == "__main__":
    main()