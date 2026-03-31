"""
Application Configuration
All settings can be overridden via environment variables or a .env file.
"""

from pathlib import Path
from typing import List, Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="LLM_",
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Server
    host: str = "0.0.0.0"
    port: int = 5000
    debug: bool = False
    workers: int = 1

    # Auth
    api_key: Optional[str] = None
    admin_key: Optional[str] = None

    # Paths
    user_data_dir: str = "user_data"
    model_dir: str = "user_data/models"
    lora_dir: str = "user_data/loras"
    presets_dir: str = "user_data/presets"
    characters_dir: str = "user_data/characters"

    # Model defaults
    default_model: str = "None"
    loader: Optional[str] = None
    ctx_size: int = 0
    gpu_layers: int = -1
    cache_type: str = "fp16"

    # Generation defaults
    max_tokens: int = 512
    temperature: float = 1.0
    top_p: float = 1.0
    top_k: int = 0
    repetition_penalty: float = 1.0
    seed: int = -1

    # Sampling
    min_p: float = 0.0
    typical_p: float = 1.0
    epsilon_cutoff: float = 0.0
    eta_cutoff: float = 0.0
    tfs: float = 1.0
    top_a: float = 0.0
    smoothing_factor: float = 0.0
    smoothing_curve: float = 1.0
    dynatemp_low: float = 1.0
    dynatemp_high: float = 1.0
    dynatemp_exponent: float = 1.0
    dry_multiplier: float = 0.0
    dry_allowed_length: int = 2
    dry_base: float = 1.75
    dry_sequence_breakers: str = '["\\n", ":", "\\"", "*"]'
    xtc_threshold: float = 0.1
    xtc_probability: float = 0.0
    mirostat_mode: int = 0
    mirostat_tau: float = 5.0
    mirostat_eta: float = 0.1
    guidance_scale: float = 1.0
    penalty_alpha: float = 0.0
    repetition_penalty_range: int = 1024
    encoder_repetition_penalty: float = 1.0
    no_repeat_ngram_size: int = 0
    frequency_penalty: float = 0.0
    presence_penalty: float = 0.0
    sampler_priority: List[str] = []
    do_sample: bool = True
    dynamic_temperature: bool = False
    temperature_last: bool = False
    enable_thinking: bool = False
    reasoning_effort: str = "medium"

    # Speculative decoding
    model_draft: Optional[str] = None
    draft_max: int = 4
    gpu_layers_draft: int = 256
    spec_type: str = "none"

    # Runtime
    idle_timeout: int = 0
    multi_user: bool = False
    verbose: bool = False
    parallel: int = 1

    # CORS
    cors_origins: List[str] = ["*"]
    cors_methods: List[str] = ["*"]
    cors_headers: List[str] = ["*"]

    @property
    def model_dir_path(self) -> Path:
        return Path(self.model_dir)

    @property
    def user_data_path(self) -> Path:
        return Path(self.user_data_dir)


settings = Settings()
