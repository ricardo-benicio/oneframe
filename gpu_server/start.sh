#!/usr/bin/env bash
# Rode dentro do pod (imagem PyTorch da RunPod ou Vast.ai, com CUDA).
# Uso: GPU_SERVER_TOKEN=seu-token bash start.sh
set -euo pipefail
cd "$(dirname "$0")"

: "${GPU_SERVER_TOKEN:?Defina GPU_SERVER_TOKEN}"
# Cache do modelo no volume persistente: não baixa ~20 GB de novo a cada pod.
export HF_HOME="${HF_HOME:-/workspace/hf}"

pip install -q -r requirements.txt
exec uvicorn server:app --host 0.0.0.0 --port "${PORT:-8000}"
