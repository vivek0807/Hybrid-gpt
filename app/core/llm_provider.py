from abc import ABC, abstractmethod


class LlmProvider(ABC):
    @abstractmethod
    def generate(
        self,
        prompt: str,
    ) -> str:
        """
        Generate an answer from the supplied prompt.
        """
        raise NotImplementedError