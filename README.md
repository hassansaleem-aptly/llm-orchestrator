# LLM Orchestrator

[![CI](https://github.com/hassansaleem-aptly/llm-orchestrator/actions/workflows/ci.yml/badge.svg)](https://github.com/hassansaleem-aptly/llm-orchestrator/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](Dockerfile)
[![OpenAI Compatible](https://img.shields.io/badge/API-OpenAI%20Compatible-green.svg)](#api-reference)

**LLM Orchestrator** is a production-grade, self-hosted LLM inference server with a fully OpenAI-compatible REST API. Load any local model — GGUF, HuggingFace, ExLlama, TensorRT-LLM — and query it with the same API your existing tools already use.

---

## Features

- **OpenAI-Compatible API** — drop-in replacement for `/v1/chat/completions`, `/v1/completions`, `/v1/embeddings`, and more
- **Multi-backend** — llama.cpp (GGUF), HuggingFace Transformers, ExLlamav3, TensorRT-LLM
- **Streaming** — SSE streaming for both completions and chat
- **Tool / Function Calling** — full tool-use support with structured output parsing
- **Anthropic-Compatible Endpoint** — `/v1/messages` for Claude-format requests
- **LoRA Support** — load and unload LoRA adapters at runtime via API
- **Auth** — API key and admin key authentication
- **Idle Timeout** — automatic model unloading after inactivity
- **Docker Ready** — CPU, NVIDIA CUDA images included
- **Structured Logging** — Rich console + in-memory ring buffer
- **Health Check** — `/health` endpoint for load balancers and container orchestrators

---

## Quick Start

### 1. Install

```bash
git clone https://github.com/hassansaleem-aptly/llm-orchestrator.git
cd llm-orchestrator

python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

### 2. Configure

```bash
cp .env.example .env
# Edit .env — set your model path, API key, port, etc.
```

### 3. Add a Model

Place your model in `user_data/models/`:

```bash
mkdir -p user_data/models
# Copy a GGUF file, HuggingFace folder, etc.
cp ~/Downloads/mistral-7b-instruct-v0.2.Q4_K_M.gguf user_data/models/
```

### 4. Run

```bash
python main.py
```

The server starts at `http://localhost:5000`. Visit `http://localhost:5000/docs` for the interactive API reference.

---

## Docker

### CPU

```bash
docker compose up llm-orchestrator
```

### NVIDIA GPU

```bash
docker compose --profile cuda up llm-orchestrator-cuda
```

---

## API Reference

### Health

```http
GET /health
```

### Chat Completions

```http
POST /v1/chat/completions
Authorization: Bearer <api-key>

{
  "messages": [{"role": "user", "content": "Hello!"}],
  "max_tokens": 256,
  "stream": false
}
```

### Completions

```http
POST /v1/completions
Authorization: Bearer <api-key>

{
  "prompt": "The capital of France is",
  "max_tokens": 50
}
```

### List Models

```http
GET /v1/models
```

### Load a Model (admin)

```http
POST /v1/internal/model/load
Authorization: Bearer <admin-key>

{
  "model_name": "mistral-7b-instruct-v0.2.Q4_K_M.gguf",
  "args": {"gpu_layers": 35},
  "settings": {}
}
```

### Token Encode / Decode

```http
POST /v1/internal/encode   {"text": "hello world"}
POST /v1/internal/decode   {"tokens": [1, 22172, 1526]}
POST /v1/internal/token-count  {"text": "hello world"}
```

### Embeddings

```http
POST /v1/embeddings

{
  "input": "The quick brown fox",
  "model": "any"
}
```

---

## Configuration

All settings are read from environment variables (prefixed `LLM_`) or `.env`.

| Variable | Default | Description |
|---|---|---|
| `LLM_HOST` | `0.0.0.0` | Bind address |
| `LLM_PORT` | `5000` | Listen port |
| `LLM_API_KEY` | _(none)_ | Bearer token for `/v1/*` |
| `LLM_ADMIN_KEY` | _(none)_ | Bearer token for `/v1/internal/*` |
| `LLM_DEFAULT_MODEL` | `None` | Model to auto-load on startup |
| `LLM_LOADER` | _(auto)_ | `llama.cpp`, `Transformers`, `ExLlamav3`, `TensorRT-LLM` |
| `LLM_CTX_SIZE` | `0` | Context size (0 = auto) |
| `LLM_GPU_LAYERS` | `-1` | Layers to offload to GPU (-1 = all) |
| `LLM_MAX_TOKENS` | `512` | Default max generation tokens |
| `LLM_IDLE_TIMEOUT` | `0` | Minutes before auto-unload (0 = off) |
| `LLM_VERBOSE` | `false` | Log full prompts to console |
| `LLM_MODEL_DIR` | `user_data/models` | Path to model directory |

See `.env.example` for the full list.

---

## Project Structure

```
llm-orchestrator/
├── main.py                    # Entry point
├── app/
│   ├── api/
│   │   ├── server.py          # FastAPI app factory
│   │   └── v1/                # Route handlers
│   │       ├── chat.py
│   │       ├── completions.py
│   │       ├── embeddings.py
│   │       ├── health.py
│   │       ├── logits.py
│   │       ├── models.py
│   │       └── tokens.py
│   ├── core/
│   │   ├── config.py          # Pydantic settings
│   │   ├── exceptions.py      # Domain exceptions
│   │   ├── logging.py         # Rich logging + ring buffer
│   │   ├── security.py        # API key auth
│   │   └── state.py           # Global app state singleton
│   ├── schemas/
│   │   └── api_schemas.py     # Pydantic request/response models
│   └── services/
│       ├── generation_service.py
│       └── model_service.py
├── tests/
│   ├── unit/
│   └── integration/
├── docker/
│   └── nvidia/Dockerfile
├── .github/
│   ├── workflows/
│   │   ├── ci.yml
│   │   └── release.yml
│   ├── ISSUE_TEMPLATE/
│   ├── CODEOWNERS
│   └── dependabot.yml
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── pyproject.toml
├── ruff.toml
├── CONTRIBUTING.md
└── SECURITY.md
```

---

## Development

```bash
# Lint
ruff check .

# Format
ruff format .

# Test
pytest tests/ -v

# Test with coverage
pytest tests/ --cov=app --cov-report=term-missing
```

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on submitting issues and pull requests.

---

## Security

See [SECURITY.md](SECURITY.md) for responsible disclosure instructions.

---

## License

This project is licensed under the **GNU Affero General Public License v3.0**. See [LICENSE](LICENSE) for details.
