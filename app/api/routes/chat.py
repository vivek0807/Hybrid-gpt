from fastapi import APIRouter
from pydantic import BaseModel
from prometheus_client import Counter

from app.core.agent_orchestrator import AgentOrchestrator
from app.core.config import get_settings
from app.core.embedding_provider import EmbeddingProvider
from app.core.local_llm_provider import LocalLlmProvider
from app.core.prompt_builder import PromptBuilder
from app.core.retrival_service import RetrievalService
from app.core.vector_store import PostgresVectorStore


router = APIRouter(prefix="/chat", tags=["chat"])

chat_requests_total = Counter(
    "agent_chat_requests_total",
    "Total number of chat requests received by the agent",
)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    answer: str


settings = get_settings()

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

orchestrator = AgentOrchestrator(
    retrieval_service=retrieval_service,
    prompt_builder=prompt_builder,
    llm_provider=llm_provider,
)


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    chat_requests_total.inc()

    answer = orchestrator.chat(
        message=request.message,
    )

    return ChatResponse(
        answer=answer,
    )