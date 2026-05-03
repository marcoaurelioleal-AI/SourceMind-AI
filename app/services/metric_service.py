from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.metric_repository import MetricRepository
from app.schemas.metric import DocumentMetric, MetricsOverview, RagMetrics


class MetricService:
    def __init__(self, db: Session) -> None:
        self.metric_repository = MetricRepository(db)

    def overview(self, current_user: User) -> MetricsOverview:
        return MetricsOverview(**self.metric_repository.overview(current_user))

    def rag_metrics(self, current_user: User) -> RagMetrics:
        return RagMetrics(**self.metric_repository.rag_metrics(current_user))

    def document_metrics(self, current_user: User) -> list[DocumentMetric]:
        return [
            DocumentMetric(**item)
            for item in self.metric_repository.document_metrics(current_user)
        ]
