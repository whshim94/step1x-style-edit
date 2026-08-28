#!/usr/bin/env bash
# fetch_model.sh — 가중치 41.8GB 를 HF_HOME 아래로 받는다.
# 이 서버에 이미 받아 둔 캐시가 있으면 --link 로 심링크만 걸어 중복을 피한다.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export HF_HOME="${HF_HOME:-${HERE}/models}"
REPO=stepfun-ai/Step1X-Edit-v1p2
DIR="models--stepfun-ai--Step1X-Edit-v1p2"
# 이미 받아 둔 캐시가 있으면 STEP1X_CACHE 로 알려 주면 심링크만 건다
KNOWN="${STEP1X_CACHE:-/data/wh/2026-dic100-kai/model_ckpt/hf/hub/${DIR}}"

mkdir -p "${HF_HOME}/hub"
if [ "${1:-}" = "--link" ]; then
  [ -d "$KNOWN" ] || { echo "[!] 참조할 캐시가 없다: $KNOWN"; echo "    STEP1X_CACHE=<경로> 로 알려 주거나, --link 없이 돌려 새로 받아라"; exit 1; }
  ln -sfn "$KNOWN" "${HF_HOME}/hub/${DIR}"
  echo "[ok] 심링크: ${HF_HOME}/hub/${DIR} → ${KNOWN}"
  exit 0
fi
"${HERE}/.venv/bin/hf" download "$REPO"
echo "[ok] 받음: ${HF_HOME}/hub/${DIR}"
