#!/usr/bin/env bash
# verify.sh — 예시 2장으로 끝까지 도는지 확인한다(설치 검수용).
# 바깥 환경을 완전히 비운 채로 부른다 — 그래야 "다른 환경에서도 도는가"를 실제로 시험한다.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="${1:-${HERE}/examples/output}"

env -i HOME="$HOME" TERM="${TERM:-xterm}" PATH=/usr/bin:/bin \
  bash -lc "cd '${HERE}' && ./run.sh --input examples/input --variants V_winter,V_golden --out '${OUT}' --overwrite"

n=$(ls "${OUT}"/*.png 2>/dev/null | wc -l)
echo "---"
[ "$n" -ge 4 ] || { echo "[!] 출력이 ${n}장뿐이다 (4장이어야 한다)"; exit 1; }
"${HERE}/.venv/bin/python" - "$OUT" "${HERE}/examples/input" <<'PY'
import sys
from pathlib import Path
from PIL import Image
import numpy as np
out, inp = Path(sys.argv[1]), Path(sys.argv[2])
bad = 0
for p in sorted(out.glob("*.png")):
    stem = p.stem.split("__")[0]
    src = Image.open(inp / f"{stem}.png").convert("RGB")
    gen = Image.open(p).convert("RGB")
    d = float(np.abs(np.asarray(src, np.float32) - np.asarray(gen, np.float32)).mean())
    ok = gen.size == src.size and 1.0 < d < 90.0     # 크기 같고, 그대로도 아니고 딴 그림도 아니다
    print(f"  {p.name:44} {gen.size}  평균차 {d:5.1f}  {'OK' if ok else 'FAIL'}")
    bad += not ok
raise SystemExit(1 if bad else 0)
PY
echo "[ok] 검증 통과 — ${OUT}"
