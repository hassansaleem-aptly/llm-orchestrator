from fastapi import APIRouter, Depends
from app.core.security import verify_api_key, verify_admin_key
from app.schemas import (
    LoadLorasRequest,
    LoadModelRequest,
    LoraListResponse,
    ModelInfoResponse,
    ModelListResponse,
)

router = APIRouter()
check_key = [Depends(verify_api_key)]
check_admin = [Depends(verify_admin_key)]


@router.get("/models", dependencies=check_key, response_model=ModelListResponse)
async def list_models():
    import modules.api.models as backend  # type: ignore[import]
    return backend.list_models_openai_format()


@router.get("/internal/model/info", dependencies=check_key, response_model=ModelInfoResponse)
async def model_info():
    import modules.api.models as backend  # type: ignore[import]
    return backend.get_current_model_info()


@router.post("/internal/model/load", dependencies=check_admin)
async def load_model(request: LoadModelRequest):
    import modules.api.models as backend  # type: ignore[import]
    backend._load_model(request.model_dump())
    return {"status": "ok"}


@router.post("/internal/model/unload", dependencies=check_admin)
async def unload_model():
    from modules.models import unload_model as _unload  # type: ignore[import]
    _unload()
    return {"status": "ok"}


@router.get("/internal/loras", dependencies=check_key, response_model=LoraListResponse)
async def list_loras():
    import modules.api.models as backend  # type: ignore[import]
    return backend.list_loras()


@router.post("/internal/loras/load", dependencies=check_admin)
async def load_loras(request: LoadLorasRequest):
    import modules.api.models as backend  # type: ignore[import]
    backend.load_loras(request.lora_names)
    return {"status": "ok"}


@router.post("/internal/loras/unload", dependencies=check_admin)
async def unload_loras():
    import modules.api.models as backend  # type: ignore[import]
    backend.unload_all_loras()
    return {"status": "ok"}
