from fastapi import APIRouter, Depends
from app.core.security import verify_api_key
from app.schemas import EmbeddingsRequest, EmbeddingsResponse

router = APIRouter()
check_key = [Depends(verify_api_key)]


@router.post("/embeddings", dependencies=check_key, response_model=EmbeddingsResponse)
async def create_embeddings(request: EmbeddingsRequest):
    import modules.api.embeddings as backend  # type: ignore[import]
    return backend.get_embeddings(request.model_dump())
