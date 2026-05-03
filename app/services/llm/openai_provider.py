from openai import OpenAI


class OpenAIProvider:
    provider_name = "openai"

    def __init__(
        self,
        api_key: str,
        chat_model: str,
        embedding_model: str,
        embedding_dimension: int,
    ) -> None:
        self.client = OpenAI(api_key=api_key)
        self.model_name = chat_model
        self.embedding_model = embedding_model
        self.embedding_dimension = embedding_dimension

    def generate_answer(self, prompt: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
        )
        return response.choices[0].message.content or ""

    def generate_embedding(self, text: str) -> list[float]:
        response = self.client.embeddings.create(
            model=self.embedding_model,
            input=text,
            dimensions=self.embedding_dimension,
        )
        return list(response.data[0].embedding)
