#!/usr/bin/env bash
# run.sh — 어느 환경에서 불러도 이 패키지 안의 것만 쓴다.
#
# 바깥 환경(conda·PYTHONPATH·PYTHONHOME·다른 venv)을 일부러 지우고 이 폴더의 .venv 로만 돈다.
# 모델 가중치는 HF_HOME 아래에서 찾고, 없으면 scripts/fetch_model.sh 가 받는다.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

PY="${HERE}/.venv/bin/python"
[ -x "$PY" ] || { echo "[!] .venv 가 없다 — bash scripts/setup_env.sh 를 먼저 돌려라"; exit 1; }

# 바깥 파이썬 환경 차단
unset PYTHONPATH PYTHONHOME CONDA_PREFIX || true
export PYTHONNOUSERSITE=1

# 가중치 위치 (원하면 밖에서 HF_HOME 을 주면 그것이 이긴다)
export HF_HOME="${HF_HOME:-${HERE}/models}"
export HF_HUB_DISABLE_TELEMETRY=1
export TOKENIZERS_PARALLELISM=false
export PYTORCH_CUDA_ALLOC_CONF="${PYTORCH_CUDA_ALLOC_CONF:-expandable_segments:True}"

SNAP="${HF_HOME}/hub/models--stepfun-ai--Step1X-Edit-v1p2"
if [ ! -d "$SNAP" ]; then
  echo "[!] 가중치가 없다: ${SNAP}"
  echo "    bash ${HERE}/scripts/fetch_model.sh   (약 41.8GB · 또는 HF_HOME 을 이미 받아 둔 캐시로 지정)"
  exit 1
fi

exec "$PY" "${HERE}/src/edit.py" "$@"
