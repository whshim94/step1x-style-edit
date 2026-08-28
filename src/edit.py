"""edit.py — Step1X-Edit-v1p2(ReasonEdit-S)로 항공 영상의 스타일만 바꾼다.

객체(차량)의 위치·형태·색을 그대로 두고 계절·광원·대기·센서 느낌만 옮기는 것이 목적이라,
지시문은 색·조명 변경으로 한정돼 있다(`styles.py`). 검출 레이블을 그대로 재사용하려는
용도라 기하가 흔들리면 안 된다.

usage:
  ./run.sh --input examples/input --variants V_winter,V_golden --out examples/output
  ./run.sh --input a.png --variants ALL --gpus 0,1
  ./run.sh --list
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import styles  # noqa: E402

MODEL = "stepfun-ai/Step1X-Edit-v1p2"
EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def free_mib(idx):
    import torch
    free, _ = torch.cuda.mem_get_info(idx)
    return free // 1024 // 1024


def pick_gpus(spec):
    """--gpus 를 안 주면 여유가 많은 순으로 고른다. 반환은 (보이는 장 목록, 한 장으로 되나)."""
    import torch
    n = torch.cuda.device_count()
    if n == 0:
        raise SystemExit("CUDA 장치가 없다")
    ids = [int(x) for x in spec.split(",")] if spec else sorted(range(n), key=free_mib, reverse=True)
    free = [(i, free_mib(i)) for i in ids]
    print("[gpu] 여유(MiB): " + " · ".join(f"{i}={m}" for i, m in free), flush=True)
    single = free[0][1] >= 46000          # 41.8GB 가중치 + 활성값에 여유를 둔 값
    return [i for i, _ in free], single


def bridge(mod, dst, back):
    """모듈이 다른 장에 있을 때 입구에서 텐서를 옮겨 준다.

    이 포크는 `enable_model_cpu_offload`(프롬프트 인코딩이 `.to(module.device)` 로 cpu 를 읽는다)도
    `device_map="auto"`(트랜스포머 안에서 마스크가 다른 장에 남는다)도 못 받는다. 그래서 모듈을
    통째로 나눠 두고 이 래퍼로 잇는다.
    """
    import functools
    import torch
    fwd = mod.forward

    def move(x, d):
        if torch.is_tensor(x):
            return x.to(d)
        if isinstance(x, (list, tuple)):
            return type(x)(move(v, d) for v in x)
        if isinstance(x, dict):
            return {k: move(v, d) for k, v in x.items()}
        return x

    @functools.wraps(fwd)
    def wrapped(*a, **kw):
        return move(fwd(*move(a, dst), **move(kw, dst)), back)
    mod.forward = wrapped


def load_pipe(gpus, single):
    import torch
    from diffusers import Step1XEditPipelineV1P2
    t0 = time.time()
    pipe = Step1XEditPipelineV1P2.from_pretrained(MODEL, torch_dtype=torch.bfloat16)
    if single:
        dev = f"cuda:{gpus[0]}"
        pipe.to(dev)
        print(f"[load] {time.time()-t0:.0f}s · 전부 {dev}", flush=True)
    else:
        if len(gpus) < 2:
            raise SystemExit(f"한 장에 다 안 올라가는데 쓸 수 있는 장이 하나뿐이다 "
                             f"(여유 {free_mib(gpus[0])}MiB · 46000MiB 필요). --gpus 로 두 장을 주라")
        a, b = f"cuda:{gpus[0]}", f"cuda:{gpus[1]}"
        pipe.transformer.to(a)
        pipe.text_encoder.to(b); pipe.vae.to(b)
        bridge(pipe.transformer, a, b)
        dev = b
        print(f"[load] {time.time()-t0:.0f}s · transformer {a} · text_encoder·vae {b}", flush=True)
    for fn in ("enable_tiling", "enable_slicing"):
        if hasattr(pipe.vae, fn):
            getattr(pipe.vae, fn)()          # VAE 디코드가 1.2MP 에서 수 GiB 를 문다
    pipe.set_progress_bar_config(disable=True)
    return pipe, torch, dev


def collect(spec):
    p = Path(spec)
    if p.is_dir():
        return sorted(q for q in p.iterdir() if q.suffix.lower() in EXT)
    if p.is_file():
        return [p]
    raise SystemExit(f"입력을 못 찾았다: {spec}")


def main():
    ap = argparse.ArgumentParser(description="Step1X-Edit-v1p2 스타일 편집")
    ap.add_argument("--input", help="이미지 파일 또는 폴더")
    ap.add_argument("--out", default=str(ROOT / "examples/output"))
    ap.add_argument("--variants", default="ALL", help="ALL · 그룹(season·light·air·sensor) · 이름 목록")
    ap.add_argument("--prompt", help="사전 대신 직접 쓸 지시문(불변 조항은 자동으로 붙는다)")
    ap.add_argument("--gpus", default=os.environ.get("STEP1X_GPUS", ""), help="예: 0,1 (기본 = 여유 순)")
    ap.add_argument("--steps", type=int, default=50)
    ap.add_argument("--cfg", type=float, default=6.0)
    ap.add_argument("--no-think", action="store_true", help="모델의 thinking·reflection 을 끈다(빠르다)")
    ap.add_argument("--seed", type=int, help="고정 시드(기본 = 파일명·변형에서 정해진다)")
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--list", action="store_true", help="변형 목록만 찍고 끝낸다")
    a = ap.parse_args()

    if a.list:
        for g, vs in styles.GROUPS.items():
            print(f"[{g}] {' '.join(vs)}")
        return
    if not a.input:
        raise SystemExit("--input 이 필요하다 (--list 로 변형 목록을 볼 수 있다)")

    imgs = collect(a.input)
    variants = ["_custom"] if a.prompt else styles.resolve(a.variants)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    print(f"[plan] 이미지 {len(imgs)} × 변형 {len(variants)} = {len(imgs)*len(variants)}셀 → {out}", flush=True)

    from PIL import Image
    gpus, single = pick_gpus(a.gpus)
    pipe, torch, dev = load_pipe(gpus, single)
    think = not a.no_think

    log = []
    for ip in imgs:
        src = Image.open(ip).convert("RGB")
        for v in variants:
            name = f"{ip.stem}__{v}.png"
            dst = out / name
            if dst.exists() and not a.overwrite:
                print(f"[skip] {name}", flush=True); continue
            prompt = f"{a.prompt} {styles.KEEP}" if a.prompt else styles.prompt_of(v)
            seed = a.seed if a.seed is not None else styles.seed_of(ip.stem, v) if v != "_custom" else 0
            t0 = time.time()
            res = pipe(image=src, prompt=prompt, negative_prompt=styles.NEG,
                       num_inference_steps=a.steps, true_cfg_scale=a.cfg,
                       generator=torch.Generator(device=dev).manual_seed(seed),
                       enable_thinking_mode=think, enable_reflection_mode=think).images[0]
            if res.size != src.size:
                res = res.resize(src.size, Image.LANCZOS)
            res.save(dst)
            dt = time.time() - t0
            log.append(dict(input=str(ip), variant=v, output=str(dst), seed=seed,
                            steps=a.steps, cfg=a.cfg, think=think, sec=round(dt, 1)))
            print(f"[ok] {name}  {dt:.0f}s", flush=True)

    if log:
        f = out / "run_log.json"
        old = json.loads(f.read_text()) if f.exists() else []
        f.write_text(json.dumps(old + log, ensure_ascii=False, indent=1))
        print(f"[done] {len(log)}셀 · 기록 {f}", flush=True)


if __name__ == "__main__":
    main()
