"""styles.py — 스타일 사전 20종.

원칙 셋(이 문장들이 지키는 것):
  ① 객체가 지워지지 않는다  ② 객체 위치·형태·차체색이 남는다  ③ 너무 드라마틱하면 안 된다

그래서 어휘에서 **물질 교체**(적설·수확·물웅덩이)와 **그림자 생성 요구**를 뺐다. 색·채도·
명암·색온도만 옮긴다. 새 변형을 넣을 때도 같은 규칙을 지키고, **목록 끝에만** 추가한다
(시드가 목록 색인이라 중간에 끼우면 기존 결과가 재현되지 않는다).
"""
import zlib

STYLE = {
 # ── 계절·식생 7 ──
 "V_summer": "Shift the palette towards high summer: make the vegetation a deeper, more saturated green "
             "and the dry patches slightly darker, with a little more haze in the air.",
 "V_autumn": "Shift the palette towards late autumn: turn the grass and low vegetation ochre and "
             "russet-brown, warm the overall colour slightly, and desaturate the greens.",
 "V_winter": "Shift the palette towards midwinter: make the grass pale straw and grey-brown, desaturate "
             "the greens almost completely, add a thin light frost tone on the open ground, and cool the "
             "overall colour. Do not add a blanket of snow.",
 "V_early_spring": "Shift the palette towards early spring before the leaves are out: mostly last year's "
                   "pale dry grass with only a faint green tint coming through, and slightly cool light.",
 "V_late_autumn": "Shift the palette towards the end of autumn: deep brown and grey-brown ground, the "
                  "greens nearly gone, a slightly colder and flatter light.",
 "V_drought": "Shift the palette towards a dry spell: bleach the ground and the grass a little, raise the "
              "pale dusty tone slightly, and desaturate the greens.",
 "V_wet_ground": "Shift the palette towards just after rain: darken the ground and the roads slightly, "
                 "deepen the colour of the vegetation, and cool the overall tone a little. Do not add "
                 "puddles or reflections.",
 # ── 광원 6 (어휘를 한 단 낮춰 둔 상태다 — 올리면 지면 ΔE 가 급히 커진다) ──
 "V_morning": "Shift the light towards early morning: slightly warmer colour and slightly lower overall "
              "brightness, with a faint sense of light coming from one low direction.",
 "V_noon_harsh": "Shift the light towards high noon: slightly brighter, a little more contrast between "
                 "the lit ground and the darker vegetation, and neutral colour.",
 "V_golden": "Shift the light towards late afternoon: a slightly warm tone on the open ground and a "
             "slightly cooler tone in the shade, with a faint sense of low directional light.",
 "V_dusk": "Shift the light towards dusk: slightly cooler blue colour, a little lower contrast and a "
           "little lower brightness, with no strong direct light.",
 "V_blue_hour": "Shift the light towards the blue minutes just after sunset: cool blue-grey colour and "
                "clearly lower brightness, with flat diffuse light and no direct sun.",
 "V_overcast": "Shift the light towards a fully overcast sky: flat neutral-grey diffuse light with lower "
               "contrast and slightly muted colour.",
 # ── 대기 4 (짙어지면 객체가 사라지므로 '옅게'와 '또렷하게 유지'를 문장 안에 못박는다) ──
 "V_haze": "Add a light atmospheric haze: reduce contrast slightly with distance and lift the darkest "
           "tones a little, keeping every object clearly visible.",
 "V_fog_light": "Add a thin low fog: soften contrast a little and lift the shadows slightly, keeping "
                "every road, boundary and vehicle clearly visible. Keep the fog thin.",
 "V_dust": "Add a faint dust-laden air: a slightly yellow-brown cast over the whole frame with mildly "
           "reduced contrast, keeping every object clearly visible.",
 "V_smoke_distant": "Add a faint grey veil as if from distant smoke: slightly desaturate and lift the "
                    "dark tones, keeping every object clearly visible.",
 # ── 센서·촬영 편차 3 (기하를 전혀 건드리지 않는다) ──
 "V_lowlight_noise": "Make it look captured at lower light with a less sensitive sensor: lower brightness, "
                     "slightly muted colour and visible fine sensor noise, keeping every object visible.",
 "V_washed": "Make it look slightly over-exposed: raise the brightness, wash out the lightest ground a "
             "little and reduce overall contrast and saturation.",
 "V_wb_cool": "Shift the white balance cooler as if the camera were mis-set: a light blue-cyan cast over "
              "the whole frame with the brightness and contrast unchanged.",
}

KEEP = ("This is a colour and lighting change only. Keep the photograph itself unchanged: the same "
        "camera view, the same ground, roads, field boundaries, tire tracks, buildings and vegetation "
        "layout, and every vehicle at exactly the same position with the same outline, the same size "
        "and the same body colour. Do not replace, repaint, remove or add any object. Do not add lane "
        "markings, aircraft or any object that is not already there. Keep every existing texture and "
        "marking visible.")

NEG = ("repainted vehicles, replaced vehicles, missing vehicles, extra vehicles, added lane markings, "
       "added aircraft, snow blanket, puddles, new objects, reframed view, zoomed, rotated, warped "
       "ground, stylised illustration, oversaturated, dramatic lighting, heavy fog, blurry, watermark, "
       "text")

ORDER = list(STYLE)

GROUPS = {"season": ORDER[:7], "light": ORDER[7:13], "air": ORDER[13:17], "sensor": ORDER[17:]}


def resolve(names):
    """`ALL` · 그룹 이름(season·light·air·sensor) · 쉼표 목록을 변형 목록으로 편다."""
    if not names or names.upper() == "ALL":
        return list(ORDER)
    out = []
    for n in names.split(","):
        n = n.strip()
        if n in GROUPS:
            out += GROUPS[n]
        elif n in STYLE:
            out.append(n)
        else:
            raise SystemExit(f"모르는 변형: {n}\n쓸 수 있는 것: ALL · {' · '.join(GROUPS)} · {' '.join(ORDER)}")
    return out


def seed_of(stem, variant):
    """파일 이름과 변형으로 정해지는 고정 시드 — 같은 입력이면 언제 돌려도 같은 그림.

    `hash()` 는 프로세스마다 소금이 달라 재현이 깨지므로 crc32 를 쓴다.
    """
    return (zlib.crc32(stem.encode()) % 100000) * 100 + ORDER.index(variant)


def prompt_of(variant):
    return f"{STYLE[variant]} {KEEP}"
