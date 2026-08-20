from app.core.config import get_settings
from app.core.local_llm_provider import LocalLlmProvider
from app.core.logging_config import setup_logging


def main() -> None:
    settings = get_settings()
    setup_logging(settings.log_level)

    llm_provider = LocalLlmProvider(
        model_name=settings.llm_model,
        device=settings.llm_device,
        max_new_tokens=settings.llm_max_new_tokens,
        temperature=settings.llm_temperature,
    )

    prompt = (
        "You are a helpful personal AI assistant.\n\n"
        "User message:\n"
        "Say hello in one short sentence."
    )

    response = llm_provider.generate(prompt)

    print("\n========================================")
    print("Local LLM response")
    print("========================================")
    print(response)

    if not response:
        raise RuntimeError(
            "Local LLM returned an empty response"
        )

    print("\n========================================")
    print("Local LLM test completed successfully")
    print("========================================")


if __name__ == "__main__":
    main()