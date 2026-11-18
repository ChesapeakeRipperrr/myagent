# -*- coding: utf-8 -*-
"""Generate pelican.svg: a pelican riding a bicycle.

Pure SVG shapes only (circle / path / line / rect / ellipse / polygon) + no external
images or fonts. Geometry is computed here so the drawing stays consistent:
wheels sit exactly on the ground line, the frame is a real diamond frame, and the
pedals / feet / crank are 180 degrees apart.
"""
import math

# ---- palette -------------------------------------------------------------
SKY = "#dff1fb"
SUN = "#ffd75e"
CLOUD = "#ffffff"
GRASS = "#9ed08a"
ROAD = "#cfc6b8"
DASH = "#f6f2ea"
SHADOW = "#a89e90"
TIRE = "#2b2b2b"
SPOKE = "#8d99a3"
FRAME = "#d94f4f"
METAL = "#4a4a4a"
BODY = "#f7f4ea"
BODY_EDGE = "#c3b9a4"
WING = "#e6dfcc"
BEAK = "#f2a44a"
BEAK_EDGE = "#c9761d"
POUCH = "#f8c86a"
LEG = "#e08a2e"
EYE = "#2b2b2b"
MOTION = "#7fb6d9"
FISH = "#4f8ba3"
TEXT = "#3b4a55"

# ---- geometry ------------------------------------------------------------
W, H = 800, 600
R = 85                       # wheel radius
GROUND_Y = 500               # where the tyres touch the road
CY = GROUND_Y - R            # wheel centre height
REAR = (240, CY)
FRONT = (540, CY)
BB = (390, CY)               # bottom bracket (crank axle)
SEAT = (345, CY - 115)       # seat cluster  -> (345, 300)
HT1 = (500, CY - 95)         # head tube bottom
HT2 = (516, CY - 149)        # head tube top / stem
GRIP = (558, HT2[1] - 16)    # handlebar grip
HEAD = (470, 118)
CRANK = 52                   # crank arm length
CRANK_A = math.radians(122)  # forward pedal angle

PED1 = (BB[0] + CRANK * math.cos(CRANK_A), BB[1] - CRANK * math.sin(CRANK_A))
PED2 = (BB[0] - CRANK * math.cos(CRANK_A), BB[1] + CRANK * math.sin(CRANK_A))


def spokes(cx, cy, r, n=8):
    out = []
    for i in range(n):
        a = math.pi * 2 * i / n
        out.append(
            '<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" '
            'stroke="{c}" stroke-width="2"/>'.format(
                cx=cx, cy=cy, x=cx + r * math.cos(a), y=cy + r * math.sin(a), c=SPOKE))
    return "\n      ".join(out)


def wheel(cx, cy, dur):
    return f'''<g>
      <animateTransform attributeName="transform" attributeType="XML" type="rotate"
                        from="0 {cx} {cy}" to="360 {cx} {cy}" dur="{dur}" repeatCount="indefinite"/>
      <circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{TIRE}" stroke-width="9"/>
      <circle cx="{cx}" cy="{cy}" r="{R - 13}" fill="none" stroke="{SPOKE}" stroke-width="3"/>
      {spokes(cx, cy, R - 15)}
      <circle cx="{cx}" cy="{cy}" r="9" fill="{METAL}" stroke="{TIRE}" stroke-width="2"/>
    </g>'''


svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img">
  <title>学号-鹈鹕骑车 · Pelican riding a bicycle</title>
  <desc>一只鹈鹕骑着一辆红色自行车：两个转动的辐条车轮、钻石车架、长喙和鼓鼓的喉囊（里面还有一条鱼）。
Pelican riding a bicycle, drawn with plain SVG shapes.</desc>

  <!-- ================= 背景 background ================= -->
  <rect x="0" y="0" width="{W}" height="{H}" fill="{SKY}"/>
  <circle cx="706" cy="86" r="44" fill="{SUN}"/>
  <ellipse cx="118" cy="104" rx="58" ry="24" fill="{CLOUD}"/>
  <ellipse cx="176" cy="120" rx="42" ry="18" fill="{CLOUD}"/>
  <ellipse cx="612" cy="152" rx="50" ry="20" fill="{CLOUD}" opacity="0.85"/>
  <rect x="0" y="{GROUND_Y - 14}" width="{W}" height="14" fill="{GRASS}"/>
  <rect x="0" y="{GROUND_Y}" width="{W}" height="{H - GROUND_Y}" fill="{ROAD}"/>
  <line x1="24" y1="550" x2="124" y2="550" stroke="{DASH}" stroke-width="6"/>
  <line x1="204" y1="550" x2="304" y2="550" stroke="{DASH}" stroke-width="6"/>
  <line x1="384" y1="550" x2="484" y2="550" stroke="{DASH}" stroke-width="6"/>
  <line x1="564" y1="550" x2="664" y2="550" stroke="{DASH}" stroke-width="6"/>
  <ellipse cx="390" cy="{GROUND_Y}" rx="230" ry="14" fill="{SHADOW}" opacity="0.35"/>

  <!-- 速度线 motion lines -->
  <path d="M 58 244 h 92" stroke="{MOTION}" stroke-width="6" stroke-linecap="round" fill="none"/>
  <path d="M 26 296 h 112" stroke="{MOTION}" stroke-width="6" stroke-linecap="round" fill="none"/>
  <path d="M 66 348 h 84" stroke="{MOTION}" stroke-width="6" stroke-linecap="round" fill="none"/>

  <!-- ============ 车 + 鸟（整体轻微上下起伏 = 踩踏节奏） ============ -->
  <g>
    <animateTransform attributeName="transform" attributeType="XML" type="translate"
                      values="0 0; 0 -5; 0 0" dur="1.1s" repeatCount="indefinite"/>

    <!-- 两个车轮 wheels -->
    {wheel(REAR[0], REAR[1], "1.6s")}
    {wheel(FRONT[0], FRONT[1], "1.6s")}

    <!-- 车架 frame (diamond) -->
    <g stroke="{FRAME}" stroke-width="10" stroke-linecap="round" fill="none">
      <line x1="{BB[0]}" y1="{BB[1]}" x2="{REAR[0]}" y2="{REAR[1]}"/>
      <line x1="{SEAT[0]}" y1="{SEAT[1]}" x2="{REAR[0]}" y2="{REAR[1]}"/>
      <line x1="{BB[0]}" y1="{BB[1]}" x2="{SEAT[0]}" y2="{SEAT[1]}"/>
      <line x1="{BB[0]}" y1="{BB[1]}" x2="{HT1[0]}" y2="{HT1[1]}"/>
      <line x1="{SEAT[0]}" y1="{SEAT[1]}" x2="{HT1[0]}" y2="{HT1[1]}"/>
      <line x1="{HT1[0]}" y1="{HT1[1]}" x2="{HT2[0]}" y2="{HT2[1]}"/>
      <line x1="{HT1[0]}" y1="{HT1[1]}" x2="{FRONT[0]}" y2="{FRONT[1]}"/>
    </g>

    <!-- 车把 handlebar + 铃铛 bell -->
    <path d="M {HT2[0]} {HT2[1]} q 22 -24 44 -12" stroke="{METAL}" stroke-width="8"
          fill="none" stroke-linecap="round"/>
    <path d="M 518 {HT2[1] - 4} a 13 13 0 0 1 26 0 z" fill="{SUN}" stroke="{BEAK_EDGE}" stroke-width="2"/>
    <circle cx="{GRIP[0]}" cy="{GRIP[1]}" r="7" fill="{TIRE}"/>

    <!-- 车座 saddle -->
    <polygon points="306,298 372,286 378,298 314,310" fill="{METAL}"/>

    <!-- 曲柄链条 crank, chainring, chain -->
    <path d="M {BB[0]} {BB[1]} L {REAR[0]} {REAR[1]}" stroke="{METAL}" stroke-width="3"
          stroke-dasharray="6 5" fill="none"/>
    <circle cx="{BB[0]}" cy="{BB[1]}" r="16" fill="{METAL}" stroke="{TIRE}" stroke-width="2"/>
    <line x1="{BB[0]}" y1="{BB[1]}" x2="{PED1[0]:.0f}" y2="{PED1[1]:.0f}" stroke="{TIRE}" stroke-width="6"/>
    <line x1="{BB[0]}" y1="{BB[1]}" x2="{PED2[0]:.0f}" y2="{PED2[1]:.0f}" stroke="{TIRE}" stroke-width="6"/>
    <rect x="{PED1[0] - 22:.0f}" y="{PED1[1] - 5:.0f}" width="44" height="11" rx="3" fill="{LEG}"/>
    <rect x="{PED2[0] - 22:.0f}" y="{PED2[1] - 5:.0f}" width="44" height="11" rx="3" fill="{LEG}"/>

    <!-- ================= 鹈鹕 pelican ================= -->
    <!-- 尾羽 tail feathers -->
    <polygon points="238,232 172,198 182,256 246,270" fill="{WING}" stroke="{BODY_EDGE}" stroke-width="3"/>

    <!-- 腿 legs (drawn first so the body covers the tops) -->
    <path d="M 328 290 C 336 344 344 {PED1[1] - 14:.0f} {PED1[0]:.0f} {PED1[1] - 6:.0f}"
          stroke="{BODY_EDGE}" stroke-width="12" fill="none" stroke-linecap="round"/>
    <path d="M 328 290 C 336 344 344 {PED1[1] - 14:.0f} {PED1[0]:.0f} {PED1[1] - 6:.0f}"
          stroke="{LEG}" stroke-width="8" fill="none" stroke-linecap="round"/>
    <path d="M 358 292 C 388 322 {PED2[0] - 26:.0f} {PED2[1] - 22:.0f} {PED2[0]:.0f} {PED2[1] - 6:.0f}"
          stroke="{BODY_EDGE}" stroke-width="12" fill="none" stroke-linecap="round"/>
    <path d="M 358 292 C 388 322 {PED2[0] - 26:.0f} {PED2[1] - 22:.0f} {PED2[0]:.0f} {PED2[1] - 6:.0f}"
          stroke="{LEG}" stroke-width="8" fill="none" stroke-linecap="round"/>
    <!-- 脚 webbed feet -->
    <polygon points="{PED1[0] - 24:.0f},{PED1[1] - 8:.0f} {PED1[0] + 22:.0f},{PED1[1] - 14:.0f} {PED1[0] + 24:.0f},{PED1[1] + 2:.0f} {PED1[0] - 20:.0f},{PED1[1] + 4:.0f}"
             fill="{LEG}" stroke="{BEAK_EDGE}" stroke-width="2"/>
    <polygon points="{PED2[0] - 24:.0f},{PED2[1] - 8:.0f} {PED2[0] + 22:.0f},{PED2[1] - 14:.0f} {PED2[0] + 24:.0f},{PED2[1] + 2:.0f} {PED2[0] - 20:.0f},{PED2[1] + 4:.0f}"
             fill="{LEG}" stroke="{BEAK_EDGE}" stroke-width="2"/>

    <!-- 脖子 neck: outline stroke first, body-coloured stroke on top -->
    <path d="M 368 224 C 398 176 418 140 452 120" stroke="{BODY_EDGE}" stroke-width="42"
          fill="none" stroke-linecap="round"/>
    <path d="M 368 224 C 398 176 418 140 452 120" stroke="{BODY}" stroke-width="34"
          fill="none" stroke-linecap="round"/>

    <!-- 身体 body -->
    <ellipse cx="316" cy="244" rx="92" ry="56" fill="{BODY}" stroke="{BODY_EDGE}" stroke-width="4"
             transform="rotate(-10 316 244)"/>

    <!-- 翅膀 wing folded on the body -->
    <path d="M 250 236 C 288 302 366 296 396 250 C 350 272 296 262 250 236 Z"
          fill="{WING}" stroke="{BODY_EDGE}" stroke-width="3"/>
    <path d="M 296 266 q 20 16 44 12" stroke="{BODY_EDGE}" stroke-width="3" fill="none"/>
    <path d="M 326 274 q 18 12 40 8" stroke="{BODY_EDGE}" stroke-width="3" fill="none"/>

    <!-- 伸出去握车把的翅膀 wing-as-arm -->
    <path d="M 380 244 C 448 270 512 268 552 {GRIP[1] + 2}" stroke="{BODY_EDGE}" stroke-width="24"
          fill="none" stroke-linecap="round"/>
    <path d="M 380 244 C 448 270 512 268 552 {GRIP[1] + 2}" stroke="{WING}" stroke-width="18"
          fill="none" stroke-linecap="round"/>

    <!-- 头 head + 冠羽 crest -->
    <path d="M 452 92 q -14 -22 4 -32" stroke="{BODY_EDGE}" stroke-width="6" fill="none"
          stroke-linecap="round"/>
    <circle cx="{HEAD[0]}" cy="{HEAD[1]}" r="32" fill="{BODY}" stroke="{BODY_EDGE}" stroke-width="4"/>

    <!-- 大喙 upper mandible -->
    <polygon points="492,102 636,138 630,152 488,124" fill="{BEAK}" stroke="{BEAK_EDGE}" stroke-width="3"/>
    <!-- 喉囊 pouch (big sac under the beak) -->
    <path d="M 490 124 C 502 236 596 258 630 150 L 490 124 Z" fill="{POUCH}"
          stroke="{BEAK_EDGE}" stroke-width="3"/>
    <path d="M 512 150 C 524 214 578 224 604 176" stroke="{BEAK_EDGE}" stroke-width="2"
          fill="none" opacity="0.7"/>
    <!-- 囊里的小鱼 fish swimming in the pouch -->
    <polygon points="544,190 574,180 574,200" fill="{FISH}"/>
    <polygon points="574,180 590,172 590,208 574,200" fill="{FISH}" opacity="0.85"/>
    <circle cx="552" cy="188" r="2.5" fill="{CLOUD}"/>

    <!-- 眼睛 eye -->
    <circle cx="478" cy="110" r="6.5" fill="{EYE}"/>
    <circle cx="480" cy="108" r="2" fill="{CLOUD}"/>
  </g>

  <!-- 标题文字 caption -->
  <text x="400" y="586" font-family="Segoe UI, Microsoft YaHei, sans-serif" font-size="24"
        fill="{TEXT}" text-anchor="middle">学号-鹈鹕骑车 · Pelican riding a bicycle</text>
</svg>
'''

with open("pelican.svg", "w", encoding="utf-8", newline="\n") as fh:
    fh.write(svg)
print("pelican.svg written:", len(svg), "chars")
print("wheels:", REAR, FRONT, "ground:", GROUND_Y, "pedals:", [tuple(round(v) for v in p) for p in (PED1, PED2)])
