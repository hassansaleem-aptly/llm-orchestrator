import threading
from fastapi import APIRouter, Depends
from sse_starlette import EventSourceResponse

from app.core.security import verify_api_key
from app.schemas import ChatCompletionRequest

router = APIRouter()
check_key = [Depends(verify_api_key)]


@router.post("/chat/completions", dependencies=check_key)
async def create_chat_completion(request: ChatCompletionRequest):
    import modules.api.completions as backend  # type: ignore[import]

    body = request.model_dump()
    stop_event = threading.Event()

    if request.stream:
        async def event_generator():
            for chunk in backend.stream_chat_completions(body, stop_event=stop_event):
                import json
                yield {"data": json.dumps(chunk)}

        return EventSourceResponse(event_generator())

    return backend.chat_completions(body, stop_event=stop_event)


@router.post("/chat/completions/prompt", dependencies=check_key)
async def get_chat_prompt(request: ChatCompletionRequest):
    """Return the rendered prompt without generating a reply."""
    import modules.api.completions as backend  # type: ignore[import]

    body = request.model_dump()
    return backend.get_chat_prompt(body)
