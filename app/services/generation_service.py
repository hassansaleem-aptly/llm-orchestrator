"""
Generation Service — wraps text_generation with state & lock management.
"""

from __future__ import annotations

import time
from typing import Any, Dict, Generator, Optional

from app.core.exceptions import ModelNotLoadedError
from app.core.logging import get_logger
from app.core.state import state

logger = get_logger(__name__)


class GenerationService:
    """Thin orchestration layer over the backend text_generation module."""

    def generate(
        self,
        prompt: str,
        params: Dict[str, Any],
        is_chat: bool = False,
        stop_event=None,
    ) -> Generator[str, None, None]:
        if not state.model_loaded:
            raise ModelNotLoadedError()

        cls_name = state.model.__class__.__name__
        use_parallel = (
            stop_event is not None
            and cls_name in ("Exllamav3Model", "LlamaServer", "TensorRTLLMModel")
            and (cls_name != "LlamaServer" or getattr(params, "parallel", 1) > 1)
        )

        if not use_parallel and state.generation_lock:
            state.generation_lock.acquire()

        try:
            from modules.text_generation import generate_reply  # type: ignore[import]

            for chunk in generate_reply(prompt, params, is_chat=is_chat):
                yield chunk
        finally:
            state.last_generation_time = time.time()
            if not use_parallel and state.generation_lock:
                state.generation_lock.release()

    def encode(self, text: str):
        from modules.text_generation import encode  # type: ignore[import]

        return encode(text)

    def decode(self, tokens) -> str:
        from modules.text_generation import decode  # type: ignore[import]

        return decode(tokens)

    def token_count(self, text: str) -> int:
        tokens = self.encode(text)
        return len(tokens[0]) if tokens else 0

    def stop(self) -> None:
        state.stop_everything = True
