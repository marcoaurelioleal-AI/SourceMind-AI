import hashlib
import math
import random


class MockProvider:
    provider_name = "mock"

    def __init__(self, embedding_dimension: int = 768) -> None:
        self.model_name = "mock-local-model"
        self.embedding_dimension = embedding_dimension

    def generate_answer(self, prompt: str) -> str:
        if "Contexto:\n\nPergunta:" in prompt or "Contexto:\r\n\r\nPergunta:" in prompt:
            return (
                "Não encontrei essa informação nos documentos enviados. "
                "[Resposta gerada pelo MockProvider]"
            )
        return (
            "Esta é uma resposta simulada do SourceMind AI usando MockProvider. "
            "Use Gemini ou OpenAI para respostas reais com base nos documentos."
        )

    def generate_embedding(self, text: str) -> list[float]:
        seed = int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:16], 16)
        rng = random.Random(seed)
        vector = [rng.uniform(-1.0, 1.0) for _ in range(self.embedding_dimension)]
        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]
