"""
API Schemas — OpenAI-compatible + internal endpoints
"""

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, ConfigDict, Field, validator


# ---------------------------------------------------------------------------
# Shared / generation options
# ---------------------------------------------------------------------------


class GenerationOptions(BaseModel):
    """Sampling parameters accepted by all generation endpoints."""

    preset: Optional[str] = Field(
        default=None,
        description="Name of a preset YAML file under user_data/presets/.",
    )
    temperature: float = 1.0
    top_p: float = 1.0
    top_k: int = 0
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
    repetition_penalty: float = 1.0
    repetition_penalty_range: int = 1024
    encoder_repetition_penalty: float = 1.0
    no_repeat_ngram_size: int = 0
    penalty_alpha: float = 0.0
    guidance_scale: float = 1.0
    mirostat_mode: int = 0
    mirostat_tau: float = 5.0
    mirostat_eta: float = 0.1
    frequency_penalty: float = 0.0
    presence_penalty: float = 0.0
    prompt_lookup_num_tokens: int = 0
    max_tokens_second: int = 0
    do_sample: bool = True
    dynamic_temperature: bool = False
    temperature_last: bool = False
    auto_max_new_tokens: bool = False
    ban_eos_token: bool = False
    add_bos_token: bool = True
    enable_thinking: bool = False
    reasoning_effort: str = "medium"
    skip_special_tokens: bool = True
    static_cache: bool = False
    truncation_length: int = 0
    seed: int = -1
    sampler_priority: Optional[Union[List[str], str]] = None
    custom_token_bans: str = ""
    negative_prompt: str = ""
    grammar_string: str = ""


# ---------------------------------------------------------------------------
# Tool / function calling
# ---------------------------------------------------------------------------


class ToolParameters(BaseModel):
    model_config = ConfigDict(extra="allow")
    properties: Optional[Dict[str, Any]] = None
    required: Optional[List[str]] = None
    type: str
    description: Optional[str] = None


class ToolFunction(BaseModel):
    model_config = ConfigDict(extra="allow")
    description: Optional[str] = None
    name: str
    parameters: Optional[ToolParameters] = None


class ToolDefinition(BaseModel):
    function: ToolFunction
    type: str


class FunctionCall(BaseModel):
    name: str
    arguments: Optional[str] = None
    parameters: Optional[str] = None

    @validator("arguments", allow_reuse=True)
    def require_args_or_params(cls, v, values, **kwargs):  # noqa: N805
        if not v and not values.get("parameters"):
            raise ValueError("Either 'arguments' or 'parameters' must be provided.")
        return v


class ToolCall(BaseModel):
    id: str
    index: int
    type: str
    function: FunctionCall


class StreamOptions(BaseModel):
    include_usage: Optional[bool] = False


# ---------------------------------------------------------------------------
# Completions (OpenAI /v1/completions)
# ---------------------------------------------------------------------------


class CompletionRequest(GenerationOptions):
    model: Optional[str] = Field(default=None, description="Unused; change via /v1/internal/model/load.")
    prompt: Optional[Union[str, List[str]]] = None
    messages: Optional[List[Dict]] = None
    best_of: Optional[int] = 1
    echo: Optional[bool] = False
    logit_bias: Optional[Dict] = None
    logprobs: Optional[int] = None
    max_tokens: Optional[int] = 512
    n: Optional[int] = 1
    stop: Optional[Union[str, List[str]]] = None
    stream: Optional[bool] = False
    stream_options: Optional[StreamOptions] = None
    suffix: Optional[str] = None


class CompletionChoice(BaseModel):
    index: int
    finish_reason: Optional[str]
    text: str
    logprobs: Optional[Any] = None


class CompletionUsage(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class CompletionResponse(BaseModel):
    id: str
    object: str = "text_completion"
    created: int = Field(default_factory=lambda: int(time.time()))
    model: str
    choices: List[CompletionChoice]
    usage: Optional[CompletionUsage] = None


# ---------------------------------------------------------------------------
# Chat Completions (OpenAI /v1/chat/completions)
# ---------------------------------------------------------------------------


class ChatMessage(BaseModel):
    role: str
    content: Optional[Union[str, List[Any]]] = None
    name: Optional[str] = None
    tool_calls: Optional[List[ToolCall]] = None
    tool_call_id: Optional[str] = None


class ChatCompletionRequest(GenerationOptions):
    model: Optional[str] = Field(default=None, description="Unused; change via /v1/internal/model/load.")
    messages: List[Dict[str, Any]]
    best_of: Optional[int] = 1
    frequency_penalty: Optional[float] = 0.0
    function_call: Optional[Any] = None
    functions: Optional[List[Any]] = None
    logit_bias: Optional[Dict] = None
    logprobs: Optional[bool] = False
    top_logprobs: Optional[int] = None
    max_tokens: Optional[int] = 512
    n: Optional[int] = 1
    presence_penalty: Optional[float] = 0.0
    stop: Optional[Union[str, List[str]]] = None
    stream: Optional[bool] = False
    stream_options: Optional[StreamOptions] = None
    temperature: Optional[float] = 1.0
    top_p: Optional[float] = 1.0
    tools: Optional[List[Dict]] = None
    tool_choice: Optional[Any] = None
    user: Optional[str] = None

    # Internal extensions
    chat_template_str: Optional[str] = None
    instruction_template_str: Optional[str] = None
    character: Optional[str] = None
    name1: Optional[str] = None
    name2: Optional[str] = None
    context: Optional[str] = None
    system_message: Optional[str] = None
    continue_: Optional[bool] = False
    chat_instruct_command: Optional[str] = None


class ChatCompletionChoice(BaseModel):
    index: int
    finish_reason: Optional[str]
    message: ChatMessage
    logprobs: Optional[Any] = None
    delta: Optional[Any] = None


class ChatCompletionResponse(BaseModel):
    id: str
    object: str = "chat.completion"
    created: int = Field(default_factory=lambda: int(time.time()))
    model: str
    choices: List[ChatCompletionChoice]
    usage: Optional[CompletionUsage] = None


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------


class ModelInfo(BaseModel):
    id: str
    object: str = "model"
    created: int = 0
    owned_by: str = "user"


class ModelListResponse(BaseModel):
    object: str = "list"
    data: List[ModelInfo]


class ModelInfoResponse(BaseModel):
    model_name: str
    lora_names: List[str]
    loader: Optional[str]
    shared_settings: Dict[str, Any] = {}


class LoadModelRequest(BaseModel):
    model_name: str
    args: Optional[Dict[str, Any]] = None
    settings: Optional[Dict[str, Any]] = None


class LoadLorasRequest(BaseModel):
    lora_names: List[str]


class LoraListResponse(BaseModel):
    lora_names: List[str]


# ---------------------------------------------------------------------------
# Tokens / Encode / Decode
# ---------------------------------------------------------------------------


class EncodeRequest(BaseModel):
    text: str


class EncodeResponse(BaseModel):
    tokens: List[int]
    length: int


class DecodeRequest(BaseModel):
    tokens: List[int]


class DecodeResponse(BaseModel):
    text: str


class TokenCountResponse(BaseModel):
    length: int


# ---------------------------------------------------------------------------
# Embeddings
# ---------------------------------------------------------------------------


class EmbeddingsRequest(BaseModel):
    input: Union[str, List[str]]
    model: Optional[str] = None
    encoding_format: Optional[str] = "float"


class EmbeddingObject(BaseModel):
    object: str = "embedding"
    embedding: Any
    index: int


class EmbeddingsResponse(BaseModel):
    object: str = "list"
    data: List[EmbeddingObject]
    model: str
    usage: CompletionUsage


# ---------------------------------------------------------------------------
# Logits
# ---------------------------------------------------------------------------


class LogitsRequest(BaseModel):
    prompt: str
    use_samplers: bool = False
    top_logits: int = 50
    temperature: Optional[float] = 1.0


class LogitsResponse(BaseModel):
    logprobs: Dict[str, float]


# ---------------------------------------------------------------------------
# Anthropic-compatible
# ---------------------------------------------------------------------------


class AnthropicMessage(BaseModel):
    role: str
    content: Union[str, List[Any]]


class AnthropicRequest(BaseModel):
    model: str
    messages: List[AnthropicMessage]
    system: Optional[str] = None
    max_tokens: int = 1024
    stream: Optional[bool] = False
    temperature: Optional[float] = 1.0
    top_p: Optional[float] = None
    top_k: Optional[int] = None
    stop_sequences: Optional[List[str]] = None
    tools: Optional[List[Dict]] = None
    tool_choice: Optional[Dict] = None


# ---------------------------------------------------------------------------
# Internal
# ---------------------------------------------------------------------------


class ChatPromptResponse(BaseModel):
    prompt: str


class StopGenerationRequest(BaseModel):
    pass


class HealthResponse(BaseModel):
    status: str
    model: str
    version: str
