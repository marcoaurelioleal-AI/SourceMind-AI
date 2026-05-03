from app.db.database import Base

# Import all models so Alembic can discover SQLAlchemy metadata.
from app.models.answer_feedback import AnswerFeedback  # noqa: F401
from app.models.document import Document  # noqa: F401
from app.models.document_chunk import DocumentChunk  # noqa: F401
from app.models.question import Question  # noqa: F401
from app.models.question_source import QuestionSource  # noqa: F401
from app.models.rag_metric import RagMetric  # noqa: F401
from app.models.user import User  # noqa: F401

__all__ = ["Base"]
