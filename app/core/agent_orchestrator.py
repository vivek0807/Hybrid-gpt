from app.core.llm_provider import LlmProvider
from app.core.prompt_builder import PromptBuilder
from app.core.query_router import QueryRoute, QueryRouter
from app.core.retrival_service import RetrievalService


class AgentOrchestrator:
    def __init__(
        self,
        retrieval_service: RetrievalService,
        prompt_builder: PromptBuilder,
        llm_provider: LlmProvider,
        query_router: QueryRouter,
    ) -> None:
        self.retrieval_service = retrieval_service
        self.prompt_builder = prompt_builder
        self.llm_provider = llm_provider
        self.query_router = query_router

    def chat(
        self,
        message: str,
        retrieval_limit: int = 5,
    ) -> str:
        if not message.strip():
            raise ValueError("message cannot be empty")

        decision = self.query_router.route(message)

        routes = set(decision.routes)

        if QueryRoute.WEB_SEARCH in routes:
            return (
                "This request requires current public information, "
                "but web search is not configured yet."
            )

        if QueryRoute.TOOL in routes:
            return (
                "This request requires an external tool or connected "
                "data source, but tool integrations are not configured yet."
            )

        if QueryRoute.CLOUD_LLM in routes:
            return (
                "This request requires cloud reasoning, but a cloud "
                "LLM provider is not configured yet."
            )

        if QueryRoute.LOCAL_RAG in routes:
            return self._answer_with_local_rag(
                message=message,
                retrieval_limit=retrieval_limit,
            )

        return self._answer_with_local_llm(message)

    def _answer_with_local_rag(
        self,
        message: str,
        retrieval_limit: int,
    ) -> str:
        memories = self.retrieval_service.retrieve(
            query=message,
            limit=retrieval_limit,
        )

        prompt = self.prompt_builder.build(
            user_message=message,
            memories=memories,
        )

        return self.llm_provider.generate(prompt)

    def _answer_with_local_llm(
        self,
        message: str,
    ) -> str:
        prompt = (
            "You are a helpful personal AI assistant.\n\n"
            "Answer the user's request directly and clearly.\n"
            "No personal memory context is required for this request.\n\n"
            f"User message:\n{message}\n\n"
            "Assistant response:"
        )

        return self.llm_provider.generate(prompt)