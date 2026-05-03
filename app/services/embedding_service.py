from app.services.llm.base import LLMProvider


class EmbeddingService:
    def __init__(self, provider: LLMProvider) -> None:
        self.provider = provider

    def generate_embedding(self, text: str) -> list[float]:
        return self.provider.generate_embedding(text)

    def generate_embeddings(self, texts: list[str]) -> list[list[float]]:
        return [self.generate_embedding(text) for text in texts]
