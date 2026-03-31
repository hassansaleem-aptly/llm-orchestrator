"""
Global Application State

Centralised, thread-safe mutable state for the running server.
Replaces the monolithic `shared.py` from the original codebase.
"""

from __future__ import annotations

import threading
import time
from typing import Any, Dict, List, Optional


class AppState:
    """Singleton holding all runtime mutable state."""

    _instance: Optional["AppState"] = None
    _lock: threading.Lock = threading.Lock()

    def __new__(cls) -> "AppState":
        with cls._lock:
            if cls._instance is None:
                instance = super().__new__(cls)
                instance._init()
                cls._instance = instance
        return cls._instance

    def _init(self) -> None:
        # Text model
        self.model: Any = None
        self.tokenizer: Any = None
        self.model_name: str = "None"
        self.is_seq2seq: bool = False
        self.is_multimodal: bool = False
        self.model_dirty_from_training: bool = False
        self.lora_names: List[str] = []
        self.bos_token: str = "<s>"
        self.eos_token: str = "</s>"

        # Image model
        self.image_model: Any = None
        self.image_model_name: str = "None"
        self.image_pipeline_type: Optional[str] = None

        # Generation
        self.stop_everything: bool = False
        self.generation_lock: Optional[threading.Lock] = None
        self.processing_message: str = ""
        self.last_generation_time: float = time.time()

        # Runtime
        self.need_restart: bool = False
        self.settings: Dict[str, Any] = self._default_settings()

    @staticmethod
    def _default_settings() -> Dict[str, Any]:
        return {
            "mode": "chat",
            "loader": "llama.cpp",
            "instruction_template": "None",
            "truncation_length": 8192,
            "dark_theme": True,
            "prompt-notebook": "",
            "stream": True,
            "character": "Assistant",
            "name1": "You",
            "name2": "Assistant",
            "custom_stopping_strings": "",
            "default_extensions": [],
        }

    @property
    def model_loaded(self) -> bool:
        return self.model is not None and self.model_name not in (None, "None")

    def reset_model(self, keep_name: bool = False) -> None:
        self.model = None
        self.tokenizer = None
        self.lora_names = []
        self.model_dirty_from_training = False
        if not keep_name:
            self.model_name = "None"


# Module-level singleton
state = AppState()
