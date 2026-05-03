from typing import Protocol


class LLMProvider(Protocol):
    provider_name: str
    model_name: str
    embedding_dimension: int

    def generate_answer(self, prompt: str) -> str:
        raise NotImplementedError

    def generate_embedding(self, text: str) -> list[float]:
        raise NotImplementedError
