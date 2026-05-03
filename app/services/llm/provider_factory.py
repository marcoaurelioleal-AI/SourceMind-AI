import logging

from app.core.config import Settings
from app.services.llm.base import LLMProvider
from app.services.llm.mock_provider import MockProvider

logger = logging.getLogger(__name__)


def get_llm_provider(settings: Settings) -> LLMProvider:
    if settings.llm_provider == "mock":
        return MockProvider(settings.active_embedding_dimension)

    if settings.llm_provider == "gemini":
        if not settings.gemini_api_key:
            logger.warning(
                "LLM_PROVIDER=gemini but GEMINI_API_KEY is missing. Falling back to MockProvider."
            )
            return MockProvider(settings.gemini_embedding_dimension)
        from app.services.llm.gemini_provider import GeminiProvider

        return GeminiProvider(
            api_key=settings.gemini_api_key,
            chat_model=settings.gemini_chat_model,
            embedding_model=settings.gemini_embedding_model,
            embedding_dimension=settings.gemini_embedding_dimension,
        )

    if settings.llm_provider == "openai":
        if not settings.openai_api_key:
            logger.warning(
                "LLM_PROVIDER=openai but OPENAI_API_KEY is missing. Falling back to MockProvider."
            )
            return MockProvider(settings.openai_embedding_dimension)
        from app.services.llm.openai_provider import OpenAIProvider

        return OpenAIProvider(
            api_key=settings.openai_api_key,
            chat_model=settings.openai_chat_model,
            embedding_model=settings.openai_embedding_model,
            embedding_dimension=settings.openai_embedding_dimension,
        )

    logger.warning("Unknown LLM_PROVIDER=%s. Falling back to MockProvider.", settings.llm_provider)
    return MockProvider(settings.active_embedding_dimension)
