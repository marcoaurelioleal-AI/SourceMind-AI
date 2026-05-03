from types import SimpleNamespace

from app.models.document import DocumentProcessingStatus
from app.services.rag_service import RagService, SAFE_NO_CONTEXT_ANSWER
from app.services.retrieval_service import RetrievedChunk


def test_rag_prompt_contains_guardrails_context_and_question() -> None:
    prompt = RagService.build_prompt(
        question="Qual e a politica de reembolso?",
        chunks=[
            RetrievedChunk(
                chunk_id=1,
                page_number=3,
                content="A politica de reembolso permite solicitacao em ate 7 dias.",
                similarity_score=0.87,
            )
        ],
    )

    assert "Responda apenas usando o contexto fornecido." in prompt
    assert "Não encontrei essa informação nos documentos enviados." in prompt
    assert "Fonte 1 | página 3 | similaridade 0.87" in prompt
    assert "A politica de reembolso permite solicitacao em ate 7 dias." in prompt
    assert "Qual e a politica de reembolso?" in prompt


def test_rag_without_retrieved_context_returns_safe_answer_without_llm_call() -> None:
    service = RagService.__new__(RagService)
    service.settings = SimpleNamespace(retrieval_top_k=5)
    service.provider = SimpleNamespace(
        provider_name="mock",
        model_name="mock-local-model",
        generate_answer=lambda prompt: (_ for _ in ()).throw(AssertionError("LLM should not be called")),
    )
    service.document_service = SimpleNamespace(
        get_accessible_document=lambda document_id, current_user: SimpleNamespace(
            id=document_id,
            processing_status=DocumentProcessingStatus.PROCESSED,
        )
    )
    service.embedding_service = SimpleNamespace(generate_embedding=lambda text: [0.1, 0.2, 0.3])
    service.retrieval_service = SimpleNamespace(retrieve=lambda **kwargs: [])
    service.question_repository = SimpleNamespace(
        create=lambda **kwargs: SimpleNamespace(id=123),
        add_sources=lambda **kwargs: [],
    )
    service.metric_repository = SimpleNamespace(create_rag_metric=lambda **kwargs: None)

    response = service.ask_document(
        document_id=1,
        question_text="O documento fala sobre ferias?",
        current_user=SimpleNamespace(id=7),
    )

    assert response.answer == SAFE_NO_CONTEXT_ANSWER
    assert response.sources == []
    assert response.metadata.chunks_used == 0
