from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_roles
from app.models.user import User, UserRole
from app.schemas.metric import DocumentMetric, MetricsOverview, RagMetrics
from app.services.metric_service import MetricService

router = APIRouter(prefix="/metrics", tags=["metrics"])


def get_metric_service(db: Session = Depends(get_db)) -> MetricService:
    return MetricService(db)


@router.get("/overview", response_model=MetricsOverview)
def metrics_overview(
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.ANALYST)),
    service: MetricService = Depends(get_metric_service),
) -> MetricsOverview:
    return service.overview(current_user)


@router.get("/rag", response_model=RagMetrics)
def rag_metrics(
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.ANALYST)),
    service: MetricService = Depends(get_metric_service),
) -> RagMetrics:
    return service.rag_metrics(current_user)


@router.get("/documents", response_model=list[DocumentMetric])
def document_metrics(
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.ANALYST)),
    service: MetricService = Depends(get_metric_service),
) -> list[DocumentMetric]:
    return service.document_metrics(current_user)
