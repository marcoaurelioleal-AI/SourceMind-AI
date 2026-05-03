from google import genai


class GeminiProvider:
    provider_name = "gemini"

    def __init__(
        self,
        api_key: str,
        chat_model: str,
        embedding_model: str,
        embedding_dimension: int,
    ) -> None:
        self.client = genai.Client(api_key=api_key)
        self.model_name = chat_model
        self.embedding_model = embedding_model
        self.embedding_dimension = embedding_dimension

    def generate_answer(self, prompt: str) -> str:
        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
        )
        return response.text or ""

    def generate_embedding(self, text: str) -> list[float]:
        response = self.client.models.embed_content(
            model=self.embedding_model,
            contents=text,
            config={"output_dimensionality": self.embedding_dimension},
        )
        embedding = response.embeddings[0].values
        return list(embedding)
