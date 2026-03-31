"""
LLM Orchestrator - Production Entry Point
"""

import os
import signal
import sys
import time
import warnings
from pathlib import Path
from threading import Lock, Thread

import yaml

os.environ["BITSANDBYTES_NOWELCOME"] = "1"
warnings.filterwarnings("ignore", category=UserWarning)


def _setup_signal_handlers():
    from app.core.state import state
    from app.core.logging import get_logger

    logger = get_logger(__name__)

    def _handle_signal(sig, frame):
        signal.signal(signal.SIGINT, signal.SIG_DFL)
        signal.signal(signal.SIGTERM, signal.SIG_DFL)
        logger.info("Shutting down LLM Orchestrator gracefully...")
        if state.model and state.model.__class__.__name__ == "LlamaServer":
            try:
                state.model.stop()
            except Exception:
                pass
        sys.exit(0)

    signal.signal(signal.SIGINT, _handle_signal)
    signal.signal(signal.SIGTERM, _handle_signal)


def main():
    from app.core.config import settings
    from app.core.logging import get_logger, setup_logging
    from app.core.state import state
    from app.services.model_service import ModelService

    setup_logging()
    logger = get_logger(__name__)
    _setup_signal_handlers()

    logger.info("Starting LLM Orchestrator")

    # Load YAML settings if present
    settings_path = Path(settings.user_data_dir) / "settings.yaml"
    if settings_path.exists():
        logger.info(f"Loading settings from {settings_path}")
        with open(settings_path, "r", encoding="utf-8") as f:
            overrides = yaml.safe_load(f.read())
        if overrides:
            for key, value in overrides.items():
                if hasattr(settings, key):
                    setattr(settings, key, value)

    state.generation_lock = Lock()

    model_service = ModelService()

    # Auto-load model if specified
    if settings.default_model and settings.default_model != "None":
        logger.info(f"Auto-loading model: {settings.default_model}")
        model_service.load_model(settings.default_model)

    # Idle timeout thread
    if settings.idle_timeout > 0:
        t = Thread(target=model_service.unload_if_idle, daemon=True)
        t.start()

    # Launch API server
    import uvicorn
    from app.api.server import create_app

    app = create_app()
    uvicorn.run(
        app,
        host=settings.host,
        port=settings.port,
        log_level="info",
        access_log=False,
    )


if __name__ == "__main__":
    main()
