import threading
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sse_starlette import EventSourceResponse

from app.core.security import verify_api_key
from app.schemas import CompletionRequest, CompletionResponse

router = APIRouter()
check_key = [Depends(verify_api_key)]


@router.post("/completions", dependencies=check_key)
async def create_completion(request: CompletionRequest):
    import modules.api.completions as backend  # type: ignore[import]

    body = request.model_dump()
    stop_event = threading.Event()

    if request.stream:
        async def event_generator():
            for chunk in backend.stream_completions(body, stop_event=stop_event):
                import json
                yield {"data": json.dumps(chunk)}

        return EventSourceResponse(event_generator())

    return backend.completions(body, stop_event=stop_event)
