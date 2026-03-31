"""
Structured logging with Rich formatting and ring buffer.
"""

import logging
from typing import Optional


def setup_logging(level: int = logging.DEBUG) -> None:
    """Configure application-wide logging with Rich handler and ring buffer."""
    from rich.console import Console
    from rich.logging import RichHandler
    from rich.pretty import install as pretty_install
    from rich.theme import Theme
    from rich.traceback import install as traceback_install

    console = Console(
        log_time=True,
        log_time_format="%H:%M:%S",
        theme=Theme(
            {
                "traceback.border": "black",
                "traceback.border.syntax_error": "black",
                "inspect.value.border": "black",
            }
        ),
    )

    logging.basicConfig(
        level=logging.ERROR,
        format="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
        handlers=[logging.NullHandler()],
    )

    pretty_install(console=console)
    traceback_install(
        console=console,
        extra_lines=1,
        max_frames=10,
        width=console.width,
        word_wrap=False,
        indent_guides=False,
        suppress=[],
    )

    root_logger = logging.getLogger("llm-orchestrator")
    while root_logger.hasHandlers():
        root_logger.removeHandler(root_logger.handlers[0])

    root_logger.setLevel(level)

    rich_handler = RichHandler(
        show_time=True,
        omit_repeated_times=False,
        show_level=True,
        show_path=False,
        markup=False,
        rich_tracebacks=True,
        log_time_format="%H:%M:%S",
        level=level,
        console=console,
    )
    rich_handler.setLevel(level)
    root_logger.addHandler(rich_handler)

    # Ring buffer handler for in-memory log retrieval
    ring_handler = _RingBufferHandler(capacity=500)
    ring_handler.setLevel(level)
    root_logger.addHandler(ring_handler)
    root_logger.ring_buffer = ring_handler.buffer  # type: ignore[attr-defined]

    # Suppress noisy third-party loggers
    for noisy in ["urllib3", "httpx", "diffusers", "torch", "transformers"]:
        logging.getLogger(noisy).setLevel(logging.ERROR)


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """Return a child logger under the llm-orchestrator namespace."""
    base = "llm-orchestrator"
    if name:
        short = name.replace("app.", "").replace(".", ".")
        return logging.getLogger(f"{base}.{short}")
    return logging.getLogger(base)


class _RingBufferHandler(logging.StreamHandler):
    """In-memory circular log buffer."""

    def __init__(self, capacity: int = 500):
        super().__init__()
        self.capacity = capacity
        self.buffer: list[str] = []
        self.formatter = logging.Formatter(
            '{"time":"%(asctime)s","level":"%(levelname)s",'
            '"module":"%(module)s","msg":"%(message)s"}'
        )

    def emit(self, record: logging.LogRecord) -> None:
        msg = self.format(record)
        self.buffer.append(msg)
        if len(self.buffer) > self.capacity:
            self.buffer.pop(0)
