from time import perf_counter

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.models.document import DocumentProcessingStatus
from app.models.question import Question
from app.models.user import User
from app.repositories.metric_repository import MetricRepository
from app.repositories.question_repository import QuestionRepository
from app.schemas.question import QuestionAskResponse, QuestionMetadata, QuestionSourceRead
from app.services.document_service import DocumentService
from app.services.embedding_service import EmbeddingService
from app.services.llm.base import LLMProvider
from app.services.retrieval_service import RetrievedChunk, RetrievalService

SAFE_NO_CONTEXT_ANSWER = "Não encontrei essa informação nos documentos enviados."

RAG_PROMPT_TEMPLATE = """Você é o SourceMind AI, um assistente especializado em responder perguntas com base em documentos internos.

Regras:
1. Responda apenas usando o contexto fornecido.
2. Se o contexto não contiver a resposta, diga: "Não encontrei essa informação nos documentos enviados."
3. Não invente dados.
4. Não use conhecimento externo.
5. Seja claro, objetivo e profissional.
6. Quando possível, indique a fonte usada.
7. Se os trechos recuperados forem insuficientes ou conflitantes, explique a limitação.

Contexto:
{context}

Pergunta:
{question}
"""


class RagService:
    def __init__(self, db: Session, settings: Settings, provider: LLMProvider) -> None:
        self.db = db
        self.settings = settings
        self.provider = provider
        self.document_service = DocumentService(db, settings, provider)
        self.embedding_service = EmbeddingService(provider)
        self.retrieval_service = RetrievalService(db)
        self.question_repository = QuestionRepository(db)
        self.metric_repository = MetricRepository(db)

    def ask_document(self, *, document_id: int, question_text: str, current_user: User) -> QuestionAskResponse:
        document = self.document_service.get_accessible_document(document_id, current_user)
        if document.processing_status != DocumentProcessingStatus.PROCESSED:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Document must be processed before asking questions.",
            )

        started_at = perf_counter()
        question_embedding = self.embedding_service.generate_embedding(question_text)
        retrieved_chunks = self.retrieval_service.retrieve(
            document_id=document_id,
            question_embedding=question_embedding,
            top_k=self.settings.retrieval_top_k,
        )
        prompt = self.build_prompt(question=question_text, chunks=retrieved_chunks)
        answer = self.provider.generate_answer(prompt) if retrieved_chunks else SAFE_NO_CONTEXT_ANSWER
        latency_ms = int((perf_counter() - started_at) * 1000)
        was_answered = SAFE_NO_CONTEXT_ANSWER not in answer

        question = self.question_repository.create(
            user_id=current_user.id,
            document_id=document_id,
            question=question_text,
            answer=answer,
            model_used=self.provider.model_name,
            provider_used=self.provider.provider_name,
            retrieval_top_k=self.settings.retrieval_top_k,
            latency_ms=latency_ms,
        )
        sources = self.question_repository.add_sources(
            question_id=question.id,
            sources=[
                (
                    chunk.chunk_id,
                    chunk.similarity_score,
                    chunk.page_number,
                    self._excerpt(chunk.content),
                )
                for chunk in retrieved_chunks
            ],
        )
        self.metric_repository.create_rag_metric(
            question_id=question.id,
            latency_ms=latency_ms,
            retrieved_chunks_count=len(retrieved_chunks),
            was_answered=was_answered,
        )

        return QuestionAskResponse(
            question_id=question.id,
            answer=answer,
            sources=[
                QuestionSourceRead(
                    page_number=source.page_number,
                    similarity_score=source.similarity_score,
                    excerpt=source.excerpt,
                )
                for source in sources
            ],
            metadata=QuestionMetadata(
                provider_used=self.provider.provider_name,
                model_used=self.provider.model_name,
                latency_ms=latency_ms,
                chunks_used=len(retrieved_chunks),
            ),
        )

    def list_questions(self, current_user: User) -> list[Question]:
        return self.question_repository.list_for_user(current_user)

    def get_question(self, question_id: int, current_user: User) -> Question:
        question = self.question_repository.get_accessible_by_id(question_id, current_user)
        if question is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found.")
        return question

    def list_document_questions(self, document_id: int, current_user: User) -> list[Question]:
        self.document_service.get_accessible_document(document_id, current_user)
        return self.question_repository.list_by_document_id(document_id, current_user)

    @staticmethod
    def build_prompt(*, question: str, chunks: list[RetrievedChunk]) -> str:
        context = "\n\n".join(
            f"Fonte {index} | página {chunk.page_number or 'desconhecida'} | similaridade {chunk.similarity_score:.2f}\n"
            f"{chunk.content}"
            for index, chunk in enumerate(chunks, start=1)
        )
        return RAG_PROMPT_TEMPLATE.format(context=context, question=question)

    @staticmethod
    def _excerpt(content: str, max_length: int = 500) -> str:
        normalized = " ".join(content.split())
        if len(normalized) <= max_length:
            return normalized
        return f"{normalized[: max_length - 3]}..."
