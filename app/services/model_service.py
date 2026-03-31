"""
Model Service — load, unload, reload LLM backends.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Optional, Tuple

from app.core.config import settings
from app.core.exceptions import ModelLoadError, ModelNotLoadedError
from app.core.logging import get_logger
from app.core.state import state

logger = get_logger(__name__)


class ModelService:
    """Handles model lifecycle: load, unload, reload, idle-timeout."""

    SUPPORTED_LOADERS = {
        "llama.cpp",
        "Transformers",
        "ExLlamav3_HF",
        "ExLlamav3",
        "TensorRT-LLM",
    }

    def load_model(self, model_name: str, loader: Optional[str] = None) -> bool:
        logger.info(f'Loading model "{model_name}"')
        t0 = time.time()

        state.model_name = model_name
        loader = loader or settings.loader or self._detect_loader(model_name)

        if loader not in self.SUPPORTED_LOADERS:
            raise ModelLoadError(model_name, f"Unknown loader: {loader}")

        load_fn = getattr(self, f"_load_{loader.replace('.', '_').replace('-', '_').lower()}", None)
        if load_fn is None:
            raise ModelLoadError(model_name, f"No loader implementation for: {loader}")

        try:
            model, tokenizer = load_fn(model_name)
        except Exception as exc:
            raise ModelLoadError(model_name, str(exc)) from exc

        if model is None:
            raise ModelLoadError(model_name, "Loader returned None.")

        state.model = model
        state.tokenizer = tokenizer
        state.model_name = model_name
        state.lora_names = []
        state.model_dirty_from_training = False

        logger.info(f'Model "{model_name}" loaded in {time.time() - t0:.2f}s using {loader}.')
        return True

    def unload_model(self, keep_name: bool = False) -> None:
        if state.model is None:
            return

        cls_name = state.model.__class__.__name__

        if cls_name in ("Exllamav3Model", "Exllamav3HF", "TensorRTLLMModel"):
            state.model.unload()
        elif cls_name == "LlamaServer":
            state.model.stop()

        state.reset_model(keep_name=keep_name)

        if cls_name != "LlamaServer":
            self._clear_torch_cache()

        logger.info("Model unloaded.")

    def reload_model(self) -> bool:
        name = state.model_name
        self.unload_model(keep_name=True)
        return self.load_model(name)

    def unload_if_idle(self) -> None:
        """Background thread: unload after idle_timeout minutes of inactivity."""
        logger.info(f"Idle timeout set to {settings.idle_timeout} minutes.")
        while True:
            if state.generation_lock:
                with state.generation_lock:
                    idle_seconds = time.time() - state.last_generation_time
                    if idle_seconds > settings.idle_timeout * 60 and state.model is not None:
                        logger.info("Unloading model due to inactivity.")
                        self.unload_model(keep_name=True)
            time.sleep(60)

    # ------------------------------------------------------------------
    # Private loader implementations
    # ------------------------------------------------------------------

    def _detect_loader(self, model_name: str) -> str:
        model_path = Path(settings.model_dir) / model_name
        if model_path.is_file() and model_name.endswith(".gguf"):
            return "llama.cpp"
        if model_path.is_dir():
            gguf_files = list(model_path.glob("*.gguf"))
            if gguf_files:
                return "llama.cpp"
        return "Transformers"

    def _load_llama_cpp(self, model_name: str) -> Tuple:
        from modules.llama_cpp_server import LlamaServer  # type: ignore[import]

        path = Path(settings.model_dir) / model_name
        if path.is_file():
            model_file = path
        else:
            gguf_files = sorted(path.glob("*.gguf"))
            if not gguf_files:
                raise FileNotFoundError(f"No .gguf files found in {path}")
            model_file = gguf_files[0]

        model = LlamaServer(model_file)
        return model, model

    def _load_transformers(self, model_name: str) -> Tuple:
        from modules.transformers_loader import load_model_HF  # type: ignore[import]

        return load_model_HF(model_name)

    def _load_exllamav3_hf(self, model_name: str) -> Tuple:
        from modules.exllamav3_hf import Exllamav3HF  # type: ignore[import]

        model = Exllamav3HF.from_pretrained(model_name)
        return model, None

    def _load_exllamav3(self, model_name: str) -> Tuple:
        from modules.exllamav3 import Exllamav3Model  # type: ignore[import]

        return Exllamav3Model.from_pretrained(model_name)

    def _load_tensorrt_llm(self, model_name: str) -> Tuple:
        from modules.tensorrt_llm import TensorRTLLMModel  # type: ignore[import]

        model = TensorRTLLMModel.from_pretrained(model_name)
        return model, model.tokenizer

    @staticmethod
    def _clear_torch_cache() -> None:
        try:
            import torch

            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        except Exception:
            pass
