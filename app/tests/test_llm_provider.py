from app.core.config import Settings
from app.services.llm.mock_provider import MockProvider
from app.services.llm.provider_factory import get_llm_provider


def test_mock_provider_embedding_dimension() -> None:
    provider = MockProvider(embedding_dimension=32)

    embedding = provider.generate_embedding("SourceMind AI")

    assert len(embedding) == 32
    assert embedding == provider.generate_embedding("SourceMind AI")


def test_gemini_without_key_falls_back_to_mock() -> None:
    settings = Settings(llm_provider="gemini", gemini_api_key=None)

    provider = get_llm_provider(settings)

    assert provider.provider_name == "mock"
