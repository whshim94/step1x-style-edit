# step1x-style-edit

항공 영상의 **스타일만** 바꾼다 — 계절·광원·대기·센서 느낌을 옮기되 **차량의 위치·형태·색은
그대로 둔다**. 검출 레이블을 그대로 재사용하려는 용도라 기하가 흔들리면 안 된다.

모델은 `stepfun-ai/Step1X-Edit-v1p2` — 논문 *ReasonEdit*(arXiv 2511.22625)의 **ReasonEdit-S**이고
thinking·reflection 루프가 파이프라인 안에 들어 있다.

## 처음 한 번 (약 15분 · 대부분 내려받기)

```bash
git clone https://github.com/whshim94/step1x-style-edit.git && cd step1x-style-edit
bash scripts/setup_env.sh            # 자기 완결 venv (자체 torch 포함 · 5.3GB)
bash scripts/fetch_model.sh          # 가중치 41.8GB
#   같은 서버에 이미 받아 둔 캐시가 있으면:
#   STEP1X_CACHE=/어디/hub/models--stepfun-ai--Step1X-Edit-v1p2 bash scripts/fetch_model.sh --link
```

## 돌려 보기

```bash
./run.sh --list                                     # 변형 20종 목록
cp <아무 항공사진>.png examples/input/
./run.sh --input examples/input --variants V_winter,V_golden
bash scripts/verify.sh                              # 설치 검수(끝까지 도는지 · 출력 크기·변화량 확인)
```

결과는 `examples/output/<입력이름>__<변형>.png` 와 `run_log.json`(시드·소요·인자)에 남는다.

**어느 환경에서 불러도 된다.** `run.sh` 가 바깥 `PYTHONPATH`·`PYTHONHOME`·`CONDA_PREFIX` 를
지우고 이 폴더의 `.venv` 로만 돈다 — conda 안이든 다른 venv 안이든 결과가 같다.

## 쓰는 법

```bash
./run.sh --input <파일 또는 폴더> [옵션]

--variants   ALL(기본) · 그룹(season·light·air·sensor) · 이름 목록(V_winter,V_dusk)
--prompt     사전 대신 직접 쓸 지시문 — 불변 조항은 자동으로 붙는다
--out        출력 폴더 (기본 examples/output)
--gpus       예: 0,1  (기본 = 여유가 많은 순으로 자동)
--steps      기본 50      --cfg  기본 6.0
--no-think   모델의 thinking·reflection 을 끈다 (빠르지만 품질이 떨어진다)
--seed       고정 시드 (기본은 파일명·변형에서 정해져 언제 돌려도 같은 그림)
--overwrite  이미 있는 출력도 다시 만든다
```

## 예시

장면 둘에 20변형을 다 돌린 결과다(새로 돌리지 않고 개발 때 나온 것을 그대로 실었다). 지시문은 요지만 적었고 **영문 원문은 `src/styles.py` 가 정본**이다.

**원본** — 왼쪽이 장면 A, 오른쪽이 장면 B (아래 모든 결과가 같은 배치다)

<img src="examples/gallery/sample_a__original.webp" width="430"> <img src="examples/gallery/sample_b__original.webp" width="430">

### 계절·식생

**`V_summer`** · 여름 — 초목을 더 진한 녹색으로 · 건조 부분은 약간 어둡게

<img src="examples/gallery/sample_a__V_summer.webp" width="430"> <img src="examples/gallery/sample_b__V_summer.webp" width="430">

**`V_autumn`** · 가을 — 풀·초목을 황토·적갈색으로 · 녹색 탈채도

<img src="examples/gallery/sample_a__V_autumn.webp" width="430"> <img src="examples/gallery/sample_b__V_autumn.webp" width="430">

**`V_winter`** · 겨울 — 창백한 짚·회갈색 · 옅은 서릿기 · 차갑게 (적설 금지)

<img src="examples/gallery/sample_a__V_winter.webp" width="430"> <img src="examples/gallery/sample_b__V_winter.webp" width="430">

**`V_early_spring`** · 초봄 — 마른 풀 위에 옅은 초록 기미만 · 약간 차갑게

<img src="examples/gallery/sample_a__V_early_spring.webp" width="430"> <img src="examples/gallery/sample_b__V_early_spring.webp" width="430">

**`V_late_autumn`** · 늦가을 — 짙은 갈색·회갈색 · 녹색 소멸 · 평평한 빛

<img src="examples/gallery/sample_a__V_late_autumn.webp" width="430"> <img src="examples/gallery/sample_b__V_late_autumn.webp" width="430">

**`V_drought`** · 가뭄 — 지면·풀을 바래게 · 먼지 톤 · 녹색 탈채도

<img src="examples/gallery/sample_a__V_drought.webp" width="430"> <img src="examples/gallery/sample_b__V_drought.webp" width="430">

**`V_wet_ground`** · 비 온 뒤 — 지면·도로를 어둡게 · 초목 색 심화 (물웅덩이 금지)

<img src="examples/gallery/sample_a__V_wet_ground.webp" width="430"> <img src="examples/gallery/sample_b__V_wet_ground.webp" width="430">

### 광원

**`V_morning`** · 아침 — 약간 따뜻하고 어둡게 · 한 방향 저각 광원의 기미

<img src="examples/gallery/sample_a__V_morning.webp" width="430"> <img src="examples/gallery/sample_b__V_morning.webp" width="430">

**`V_noon_harsh`** · 정오 — 약간 밝게 · 지면과 초목의 대비를 조금 더 · 중성색

<img src="examples/gallery/sample_a__V_noon_harsh.webp" width="430"> <img src="examples/gallery/sample_b__V_noon_harsh.webp" width="430">

**`V_golden`** · 늦은오후 — 지면에 약간 따뜻한 톤 · 음영은 약간 차갑게

<img src="examples/gallery/sample_a__V_golden.webp" width="430"> <img src="examples/gallery/sample_b__V_golden.webp" width="430">

**`V_dusk`** · 박명 — 약간 차가운 청색 · 대비·밝기 조금 낮게 · 직사광 없음

<img src="examples/gallery/sample_a__V_dusk.webp" width="430"> <img src="examples/gallery/sample_b__V_dusk.webp" width="430">

**`V_blue_hour`** · 청색시간 — 청회색 · 밝기 분명히 낮게 · 평평한 산란광

<img src="examples/gallery/sample_a__V_blue_hour.webp" width="430"> <img src="examples/gallery/sample_b__V_blue_hour.webp" width="430">

**`V_overcast`** · 흐림 — 중성 회색 산란광 · 저대비 · 색 억제

<img src="examples/gallery/sample_a__V_overcast.webp" width="430"> <img src="examples/gallery/sample_b__V_overcast.webp" width="430">

### 대기

**`V_haze`** · 옅은 흐림 — 원거리 대비 감소 · 암부 살짝 들림

<img src="examples/gallery/sample_a__V_haze.webp" width="430"> <img src="examples/gallery/sample_b__V_haze.webp" width="430">

**`V_fog_light`** · 얇은 안개 — 대비 완화 (도로·경계·차량은 또렷하게)

<img src="examples/gallery/sample_a__V_fog_light.webp" width="430"> <img src="examples/gallery/sample_b__V_fog_light.webp" width="430">

**`V_dust`** · 먼지 — 옅은 황갈색 대기 · 대비 약간 감소

<img src="examples/gallery/sample_a__V_dust.webp" width="430"> <img src="examples/gallery/sample_b__V_dust.webp" width="430">

**`V_smoke_distant`** · 원거리 연무 — 회색 베일 · 약한 탈채도 · 암부 들림

<img src="examples/gallery/sample_a__V_smoke_distant.webp" width="430"> <img src="examples/gallery/sample_b__V_smoke_distant.webp" width="430">

### 센서·촬영 편차

**`V_lowlight_noise`** · 저조도+잡음 — 밝기 낮게 · 색 억제 · 미세 잡음

<img src="examples/gallery/sample_a__V_lowlight_noise.webp" width="430"> <img src="examples/gallery/sample_b__V_lowlight_noise.webp" width="430">

**`V_washed`** · 과다노출 — 밝기 상승 · 대비·채도 감소

<img src="examples/gallery/sample_a__V_washed.webp" width="430"> <img src="examples/gallery/sample_b__V_washed.webp" width="430">

**`V_wb_cool`** · WB 냉각 — 청록 캐스트 (밝기·대비는 유지)

<img src="examples/gallery/sample_a__V_wb_cool.webp" width="430"> <img src="examples/gallery/sample_b__V_wb_cool.webp" width="430">

모든 결과는 `--steps 50 --cfg 6.0` · thinking·reflection 켬. 시드는 파일명·변형에서 정해지는 고정값이라 같은 입력이면 언제 돌려도 같은 그림이 나온다.
## 변형을 더할 때

문장은 `src/styles.py` 가 정본이다. **새 변형을 넣을 때 지켜야 할 것 셋** — ① 물질을 바꾸라고
하지 않는다(적설·수확·물웅덩이 같은 어휘 금지) ② 그림자를 만들라고 하지 않는다 ③ 목록 **끝에만**
추가한다(시드가 목록 색인이라 중간에 끼우면 기존 결과가 재현되지 않는다).

## 이 지시문들이 왜 이렇게 조심스러운가

원본 40셀 실측에서 나온 것이다(장면 2 × 변형 20).

| 재는 것 | 관측 |
|---|---|
| 박스 중심 변위 중앙값 | 0.05 ~ 5.80px · 31/40 셀이 2px 이하 |
| 전역 어핀 적합 잔차 p95 | 0.02 ~ 0.40px — 나머지 9셀도 어핀 재투영으로 레이블이 산다 |
| 레이블 무효(기각) | **0셀** |

`strong`·`orange cast` 같은 강한 광원 어휘나 "눈으로 덮어라" 같은 물질 교체 어휘를 쓰면
모델이 장면을 다시 상상해 차량이 교체된다(그때 어핀 잔차가 12~36px 로 튄다). 지금 문장들은
그 선 아래로 낮춰 둔 상태다.

## 필요한 것

| | |
|---|---|
| GPU | 한 장에 **46GiB 이상** 여유면 단일 GPU · 아니면 두 장(트랜스포머 23GiB + 인코더·VAE 16GiB) |
| 디스크 | venv 5.3GB + 가중치 41.8GB |
| 시간 | 1셀 65~490초 (GPU 여유와 모델 내부 reflection 재시도에 따라) |
| 입력 | 아무 해상도나 된다. 내부 격자는 1168×880 이고 **출력은 입력 크기로 되돌려 준다** |

출력이 입력 크기로 돌아오므로 정규화 좌표(YOLO 등) 레이블은 그대로 쓸 수 있다.

## 가중치를 다른 데 두기

`HF_HOME` 을 주면 그것이 이긴다.

```bash
HF_HOME=/어디/캐시 ./run.sh --input a.png --variants V_dusk
```

## 폴더

```
run.sh                     실행 진입점 — 바깥 환경을 차단하고 .venv 로 돈다
src/edit.py                CLI · 장치 배치 · 생성 루프
src/styles.py              변형 20종 · 불변 조항 · 네거티브 · 시드 규칙
scripts/setup_env.sh       venv 생성
scripts/fetch_model.sh     가중치 내려받기 또는 심링크
third_party/diffusers-step1x   포크 diffusers 스냅샷(step1xedit_v1p2) — 검증한 판 그대로 동봉
requirements.txt           확인된 버전 조합
examples/input             입력(샘플 2장 포함)  examples/output  결과
examples/gallery           README 예시 이미지 42장
requirements.lock.txt      검증된 전체 핀(setup_env.sh 가 기본으로 쓴다)
models/                    기본 HF_HOME
docs/                      설치·검증 로그
```

## 걸리기 쉬운 곳

- **`enable_model_cpu_offload()` 를 쓰면 안 된다** — 프롬프트 인코딩과 thinker 가
  `.to(module.device)` 를 직접 부르는데 오프로드 상태에서는 그 값이 `cpu` 로 읽혀 장치가 어긋난다.
- **`device_map="auto"` 도 안 된다** — 트랜스포머 안에서 `text_hidden_states * text_mask` 가
  서로 다른 장을 만난다. 두 장에 나눠 쓸 때는 `edit.py` 의 `bridge()` 래퍼가 입구에서 텐서를 옮긴다.
- **`transformers` 는 4.55.0 이어야 한다** — 5.x 에서는 프로세서가 안 맞는다.
- **VAE 타일링을 켜 둔다** — 1.2MP 디코드가 수 GiB 를 물어 OOM 을 냈다.
- `megfile`·`httpx`·`qwen_vl_utils`·`importlib_metadata` 는 포크 diffusers 가 런타임에 부른다.
  `requirements.txt` 에 다 들어 있다.

## 한계

- **그림자를 만들지 않는다.** 원본 항공 영상이 산란광이라 그림자가 없고, 없는 것을 만들면 그것이
  곧 과한 변화가 된다. 강한 저각 조명이 필요하면 지시문을 직접 써야 하고(`--prompt`) 그때는
  기하가 흔들릴 수 있다.
- **레이블 검증은 이 패키지에 없다.** 이 패키지는 편집만 한다 — 변위·색차를 재서 레이블이
  유효한지 가르는 계측은 별도다.
- 밝기·색온도를 크게 옮기는 변형(`V_blue_hour`·`V_wb_cool`·`V_lowlight_noise`·`V_dusk`)은 지면
  색차가 크다. 기하는 그대로지만 "얼마나 바뀌어도 되는가"는 쓰는 쪽이 정해야 한다.

## 라이선스

이 패키지의 코드는 자유롭게 쓰라. 동봉한 `third_party/diffusers-step1x` 는 diffusers 포크
스냅샷(Apache-2.0)이고, 모델 `stepfun-ai/Step1X-Edit-v1p2` 도 Apache-2.0 이다.
