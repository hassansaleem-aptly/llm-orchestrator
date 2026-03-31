from fastapi import APIRouter, Depends
from app.core.security import verify_api_key
from app.schemas import LogitsRequest, LogitsResponse

router = APIRouter()
check_key = [Depends(verify_api_key)]


@router.post("/internal/logits", dependencies=check_key, response_model=LogitsResponse)
async def get_logits(request: LogitsRequest):
    import modules.api.logits as backend  # type: ignore[import]
    return backend.get_logits(request.model_dump())
