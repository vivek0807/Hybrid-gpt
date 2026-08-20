import json
import logging
from enum import Enum

from pydantic import BaseModel, Field, ValidationError

from app.core.llm_provider import LlmProvider


logger = logging.getLogger(__name__)


class QueryRoute(str, Enum):
    LOCAL_LLM = "LOCAL_LLM"
    LOCAL_RAG = "LOCAL_RAG"
    WEB_SEARCH = "WEB_SEARCH"
    TOOL = "TOOL"
    CLOUD_LLM = "CLOUD_LLM"


class RouteDecision(BaseModel):
    routes: list[QueryRoute]

    requires_private_data: bool = False
    requires_current_public_data: bool = False
    requires_external_tool: bool = False

    confidence: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
    )

    reason: str


class QueryRouter:
    def __init__(
        self,
        llm_provider: LlmProvider,
    ) -> None:
        self.llm_provider = llm_provider

    def route(
        self,
        message: str,
    ) -> RouteDecision:
        if not message.strip():
            raise ValueError("message cannot be empty")

        prompt = self._build_routing_prompt(message)

        logger.info(
            "Determining route for user query"
        )

        response = self.llm_provider.generate(prompt)

        try:
            decision = self._parse_response(response)

            logger.info(
                "Route decision=%s confidence=%.2f reason=%s",
                [route.value for route in decision.routes],
                decision.confidence,
                decision.reason,
            )

            return decision

        except (ValidationError, ValueError, json.JSONDecodeError):
            logger.exception(
                "Failed to parse router response. "
                "Falling back to LOCAL_RAG."
            )

            return RouteDecision(
                routes=[QueryRoute.LOCAL_RAG],
                requires_private_data=True,
                requires_current_public_data=False,
                requires_external_tool=False,
                confidence=0.0,
                reason=(
                    "Router response could not be parsed safely. "
                    "Falling back to local retrieval."
                ),
            )

    def _build_routing_prompt(
        self,
        message: str,
    ) -> str:
        return f"""
You are the routing engine for a privacy-aware hybrid personal AI agent.

Your job is ONLY to determine which capabilities are required to answer
the user's request.

Available capabilities:

LOCAL_LLM
- Use for ordinary conversation, reasoning, explanation, writing,
  coding, summarization, or other tasks that do not require stored
  personal information or current external information.

LOCAL_RAG
- Use when answering requires the user's locally stored personal data,
  memories, documents, preferences, history, transactions, projects,
  notes, or other private information.

WEB_SEARCH
- Use when answering requires current or externally changing PUBLIC
  information such as current weather, news, prices, live sports,
  recent releases, current company information, or recent events.

TOOL
- Use when the request requires an external capability or structured
  data source such as calendar, email, filesystem, calculator,
  database operation, home automation, or another connected service.

CLOUD_LLM
- Use only when advanced cloud reasoning would materially improve the
  result and local reasoning may be insufficient.
- Do NOT select CLOUD_LLM merely because a question is difficult.
- Private data must never automatically be sent to a cloud provider.

IMPORTANT ROUTING RULES:

1. Understand the meaning of the full request. Do not route based on
   isolated keywords.

2. Words such as "today", "current", or "latest" do NOT automatically
   mean WEB_SEARCH.

3. Personal/private questions should use LOCAL_RAG even if they contain
   time references.

4. A request may require MULTIPLE capabilities.

Examples:

"How much did I spend today?"
=> LOCAL_RAG

"What is the weather today?"
=> WEB_SEARCH

"What meetings do I have today?"
=> TOOL

"What am I building?"
=> LOCAL_RAG

"Explain dependency injection."
=> LOCAL_LLM

"Compare what I spent on GPUs this year with current GPU prices."
=> LOCAL_RAG + WEB_SEARCH

"Compare my calendar with my stored project deadlines."
=> TOOL + LOCAL_RAG

Return ONLY valid JSON.

Use exactly this structure:

{{
  "routes": ["LOCAL_RAG"],
  "requires_private_data": true,
  "requires_current_public_data": false,
  "requires_external_tool": false,
  "confidence": 0.95,
  "reason": "Short explanation of why these capabilities are required."
}}

User request:

{message}
""".strip()

    @staticmethod
    def _parse_response(
        response: str,
    ) -> RouteDecision:
        cleaned = response.strip()

        if cleaned.startswith("```"):
            lines = cleaned.splitlines()

            if lines and lines[0].startswith("```"):
                lines = lines[1:]

            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]

            cleaned = "\n".join(lines).strip()

        data = json.loads(cleaned)

        decision = RouteDecision.model_validate(data)

        if not decision.routes:
            raise ValueError(
                "Router returned no routes"
            )

        return decision