# LLM Orchestrator — NVIDIA CUDA build
FROM nvidia/cuda:12.4.1-cudnn-runtime-ubuntu22.04

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3.11 python3.11-dev python3-pip \
    build-essential git curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*

RUN useradd --create-home --shell /bin/bash orchestrator
WORKDIR /app

COPY requirements.txt .
RUN pip3 install --no-cache-dir --upgrade pip \
    && pip3 install --no-cache-dir -r requirements.txt \
    && pip3 install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cu124

COPY --chown=orchestrator:orchestrator . .

RUN mkdir -p user_data/models user_data/loras user_data/presets \
             user_data/characters user_data/cache \
    && chown -R orchestrator:orchestrator user_data/

USER orchestrator
EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=10s --start-period=20s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

CMD ["python3", "main.py"]
