#!/usr/bin/env bash
# setup_env.sh — 이 폴더 안에 자기 완결 venv 를 만든다(자체 torch 포함 · 약 5.3GB).
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BASE_PY="${BASE_PY:-/opt/conda/bin/python3}"     # 3.10 이면 무엇이든 된다
[ -x "$BASE_PY" ] || BASE_PY="$(command -v python3)"

echo "[1/4] venv: ${HERE}/.venv  (base=${BASE_PY})"
"$BASE_PY" -m venv "${HERE}/.venv"
"${HERE}/.venv/bin/pip" install -q --upgrade pip

echo "[2/4] torch 2.5.1 (cu121)"
"${HERE}/.venv/bin/pip" install -q --index-url https://download.pytorch.org/whl/cu121 \
    torch==2.5.1 torchvision==0.20.1

echo "[3/4] 나머지 의존성 (lock 이 있으면 그것을 쓴다 — 검증된 조합 그대로)"
if [ -f "${HERE}/requirements.lock.txt" ] && [ "${USE_LOCK:-1}" = "1" ]; then
  grep -viE '^(torch|torchvision|nvidia-|triton|diffusers)' "${HERE}/requirements.lock.txt" \
    > "${HERE}/.lock.filtered" || true
  "${HERE}/.venv/bin/pip" install -q -r "${HERE}/.lock.filtered"
  rm -f "${HERE}/.lock.filtered"
else
  "${HERE}/.venv/bin/pip" install -q -r "${HERE}/requirements.txt"
fi

echo "[4/4] 포크 diffusers (step1xedit_v1p2 브랜치 스냅샷)"
"${HERE}/.venv/bin/pip" install -q --no-deps "${HERE}/third_party/diffusers-step1x"

"${HERE}/.venv/bin/python" - <<'PY'
import torch, transformers, diffusers
from diffusers import Step1XEditPipelineV1P2
print("OK  torch", torch.__version__, "· transformers", transformers.__version__,
      "· diffusers", diffusers.__version__, "· cuda", torch.cuda.is_available())
PY
