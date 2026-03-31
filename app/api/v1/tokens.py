from fastapi import APIRouter, Depends
from app.core.security import verify_api_key
from app.schemas import (
    DecodeRequest, DecodeResponse,
    EncodeRequest, EncodeResponse,
    TokenCountResponse,
)

router = APIRouter()
check_key = [Depends(verify_api_key)]


@router.post("/internal/encode", dependencies=check_key, response_model=EncodeResponse)
async def encode(request: EncodeRequest):
    import modules.api.tokens as backend  # type: ignore[import]
    tokens, length = backend.token_encode(request.text)
    return EncodeResponse(tokens=tokens, length=length)


@router.post("/internal/decode", dependencies=check_key, response_model=DecodeResponse)
async def decode(request: DecodeRequest):
    import modules.api.tokens as backend  # type: ignore[import]
    return DecodeResponse(text=backend.token_decode(request.tokens))


@router.post("/internal/token-count", dependencies=check_key, response_model=TokenCountResponse)
async def token_count(request: EncodeRequest):
    import modules.api.tokens as backend  # type: ignore[import]
    _, length = backend.token_count(request.text)
    return TokenCountResponse(length=length)
