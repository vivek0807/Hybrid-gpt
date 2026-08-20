from app.core.agent_orchestrator import AgentOrchestrator
from app.core.config import get_settings
from app.core.embedding_provider import EmbeddingProvider
from app.core.local_llm_provider import LocalLlmProvider
from app.core.logging_config import setup_logging
from app.core.prompt_builder import PromptBuilder
from app.core.query_router import QueryRouter
from app.core.retrival_service import RetrievalService
from app.core.vector_store import PostgresVectorStore


def main() -> None:
    settings = get_settings()
    setup_logging(settings.log_level)

    embedding_provider = EmbeddingProvider(
        model_name=settings.embedding_model,
        device=settings.embedding_device,
        batch_size=settings.embedding_batch_size,
        embedding_dimension=settings.embedding_dimension,
    )

    vector_store = PostgresVectorStore()

    retrieval_service = RetrievalService(
        embedding_provider=embedding_provider,
        vector_store=vector_store,
    )

    prompt_builder = PromptBuilder()

    llm_provider = LocalLlmProvider(
        model_name=settings.llm_model,
        max_new_tokens=settings.llm_max_new_tokens,
        temperature=settings.llm_temperature,
    )

    query_router = QueryRouter(
        llm_provider=llm_provider,
    )

    orchestrator = AgentOrchestrator(
        retrieval_service=retrieval_service,
        prompt_builder=prompt_builder,
        llm_provider=llm_provider,
        query_router=query_router,
    )

    test_messages = [
        "Hello",
        "What am I building?",
        "Explain dependency injection.",
        "What is the weather today?",
        "What meetings do I have today?",
        (
            "Compare what I spent on GPUs this year "
            "with current GPU prices."
        ),
    ]

    for message in test_messages:
        print("\n========================================")
        print(f"User: {message}")
        print("========================================")

        answer = orchestrator.chat(
            message=message,
            retrieval_limit=5,
        )

        print("\nAssistant:")
        print(answer)

        if not answer.strip():
            raise RuntimeError(
                f"Orchestrator returned an empty answer for: {message}"
            )

    print("\n========================================")
    print("Agent orchestrator test completed successfully")
    print("========================================")


if __name__ == "__main__":
    main()