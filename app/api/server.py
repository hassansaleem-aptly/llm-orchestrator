"""
FastAPI Application Factory
"""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.exceptions import OrchestratorError
from app.api.v1 import completions, chat, models, tokens, embeddings, logits, health


def create_app() -> FastAPI:
    app = FastAPI(
        title="LLM Orchestrator",
        description="Production-grade LLM inference server with OpenAI-compatible API.",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=settings.cors_methods,
        allow_headers=settings.cors_headers,
    )

    # Exception handlers
    @app.exception_handler(OrchestratorError)
    async def orchestrator_error_handler(request: Request, exc: OrchestratorError):
        return JSONResponse(
            status_code=exc.code,
            content={
                "error": {
                    "message": exc.message,
                    "type": exc.__class__.__name__,
                    "code": exc.code,
                }
            },
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(request: Request, exc: RequestValidationError):
        return JSONResponse(
            status_code=422,
            content={
                "error": {
                    "message": str(exc),
                    "type": "ValidationError",
                    "code": 422,
                }
            },
        )

    # Routers
    app.include_router(health.router, tags=["Health"])
    app.include_router(completions.router, prefix="/v1", tags=["Completions"])
    app.include_router(chat.router, prefix="/v1", tags=["Chat"])
    app.include_router(models.router, prefix="/v1", tags=["Models"])
    app.include_router(tokens.router, prefix="/v1", tags=["Tokens"])
    app.include_router(embeddings.router, prefix="/v1", tags=["Embeddings"])
    app.include_router(logits.router, prefix="/v1", tags=["Logits"])

    return app
