from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import auth, documents, feedback, health, metrics, questions, users
from app.core.config import Settings
from app.core.logging import configure_logging

configure_logging()
settings = Settings()

app = FastAPI(
    title="SourceMind AI",
    description="RAG platform for grounded answers over internal documents.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(feedback.router)
app.include_router(metrics.router)
app.include_router(questions.router)
app.include_router(users.router)
