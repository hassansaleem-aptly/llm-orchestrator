# ──────────────────────────────────────────────
#  LLM Orchestrator — Dockerfile (CPU baseline)
#  For GPU builds see docker/nvidia/Dockerfile
# ──────────────────────────────────────────────

FROM python:3.11-slim AS base

# System deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    git \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Non-root user
RUN useradd --create-home --shell /bin/bash orchestrator
WORKDIR /app

# ── dependencies ──────────────────────────────
FROM base AS deps

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# ── application ───────────────────────────────
FROM deps AS app

COPY --chown=orchestrator:orchestrator . .

# Create user data directories
RUN mkdir -p user_data/models user_data/loras user_data/presets \
             user_data/characters user_data/cache user_data/logs \
    && chown -R orchestrator:orchestrator user_data/

USER orchestrator

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

CMD ["python", "main.py"]
