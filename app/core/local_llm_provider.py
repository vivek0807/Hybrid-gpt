import logging

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from app.core.llm_provider import LlmProvider


logger = logging.getLogger(__name__)


class LocalLlmProvider(LlmProvider):
    def __init__(
        self,
        model_name: str,
        max_new_tokens: int = 512,
        temperature: float = 0.3,
    ) -> None:
        if not model_name.strip():
            raise ValueError("model_name cannot be empty")

        if max_new_tokens <= 0:
            raise ValueError(
                "max_new_tokens must be greater than 0"
            )

        if temperature < 0:
            raise ValueError(
                "temperature cannot be negative"
            )

        self.model_name = model_name
        self.max_new_tokens = max_new_tokens
        self.temperature = temperature

        logger.info(
            "Loading local LLM model=%s",
            self.model_name,
        )

        self.tokenizer = AutoTokenizer.from_pretrained(
            self.model_name,
        )

        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            torch_dtype="auto",
            device_map="auto",
        )

        logger.info(
            "Local LLM loaded successfully: %s",
            self.model_name,
        )

    def generate(
        self,
        prompt: str,
    ) -> str:
        if not prompt.strip():
            raise ValueError("prompt cannot be empty")

        messages = [
            {
                "role": "user",
                "content": prompt,
            }
        ]

        inputs = self.tokenizer.apply_chat_template(
            messages,
            add_generation_prompt=True,
            enable_thinking=False,
            tokenize=True,
            return_dict=True,
            return_tensors="pt",
        ).to(self.model.device)

        generation_args = {
            "max_new_tokens": self.max_new_tokens,
            "do_sample": self.temperature > 0,
        }

        if self.temperature > 0:
            generation_args["temperature"] = self.temperature

        with torch.inference_mode():
            outputs = self.model.generate(
                **inputs,
                **generation_args,
            )

        generated_tokens = outputs[0][
            inputs["input_ids"].shape[-1]:
        ]

        response = self.tokenizer.decode(
            generated_tokens,
            skip_special_tokens=True,
        )

        return response.strip()