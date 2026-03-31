from fastapi import APIRouter
from app.core.state import state
from app.schemas import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(
        status="ok",
        model=state.model_name,
        version="1.0.0",
    )
