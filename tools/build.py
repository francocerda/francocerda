"""Genera la escena pixel del perfil: 2 temas x 2 anchos. Uso: python3 tools/build.py"""
import math, random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
FONT = {
    "F": "11111 1.... 1.... 1111. 1.... 1.... 1....", "R": "1111. 1...1 1...1 1111. 1.1.. 1..1. 1...1",
    "A": ".111. 1...1 1...1 11111 1...1 1...1 1...1", "N": "1...1 11..1 11..1 1.1.1 1..11 1..11 1...1",
    "C": ".1111 1.... 1.... 1.... 1.... 1.... .1111", "O": ".111. 1...1 1...1 1...1 1...1 1...1 .111.",
    "E": "11111 1.... 1.... 1111. 1.... 1.... 11111", "D": "1111. 1...1 1...1 1...1 1...1 1...1 1111.",
}
THEMES = {
    "dark": dict(sky=["#0d1117", "#0f1826", "#122036"], hills=["#1b3358", "#152747", "#0f1d36"], house=["#2b4d80", "#24426f", "#1f3a63"],
                 lit="#ffd27a", star="#5b7fb0", ray="#e6f1ff", part=["#a5d3ff", "#79c0ff", "#58a6ff", "#388bfd"],
                 name=["#a5d3ff", "#58a6ff"], text="#e6edf3", muted="#9aa7b5", prompt="#79c0ff", line="#30363d"),
    "light": dict(sky=["#ffffff", "#f1f7ff", "#e0eeff"], hills=["#b6d4fb", "#8fbcf5", "#6ba3ea"], house=["#d8e8ff", "#a9cbf8", "#87b5f1"],
                  lit="#ffffff", star="#c3d8f2", ray="#0a3069", part=["#0a3069", "#0550ae", "#0969da", "#218bff"],
                  name=["#0969da", "#0a3069"], text="#1f2328", muted="#59636e", prompt="#0969da", line="#d0d7de"),
}
P = 6  # lado del pixel de la escena


def r(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{extra}/>'


def name(text, x, y, px, c):
    out = []
    for i, ch in enumerate(text):
        cells = "".join(
            r(x + k * px, y + j * px, px - 1, px - 1, c["name"][j > 3])
            for j, row in enumerate(FONT[ch].split()) for k, v in enumerate(row) if v == "1")
        out.append(f'<g class="in" style="animation-delay:{i * 60}ms">{cells}</g>')
        x += 6 * px
    return "".join(out)


def scene(W, H, c, cx, spread, lean, ground, quiet):
    rnd = random.Random(8)
    cols, rows = W // P, H // P
    band = rows // 3
    out = [r(0, band * i * P, W, H, col) for i, col in enumerate(c["sky"])]
    for i in (1, 2):  # tramado entre franjas de cielo
        for dy, step in ((-4, 8), (-3, 4), (-2, 4), (-1, 2)):
            for x in range((dy % 2) * step // 2, cols, step):
                out.append(r(x * P, (band * i + dy) * P, P, P, c["sky"][i]))
    for _ in range(W // 24):
        x, y = rnd.randrange(cols), rnd.randrange(1, int(rows * .62))
        if not (x * P < quiet[0] and y * P < quiet[1]):
            out.append(r(x * P, y * P, 2, 2, c["star"]))
    top = [min(rows - 1, round(ground + 2.6 * math.sin(k / 13 + 1.2) + 1.5 * math.sin(k / 5.1) + .8 * math.sin(k / 2.3))) for k in range(cols + 1)]
    # cascada: un rayo entra y se divide; cada nivel aparece un paso despues
    tips, seen = [(cx, 0.0)], set()
    levels = []
    y = 3
    while y < rows:
        now, nxt = [], []
        for (x, v) in tips:
            gx = round(x)
            if 0 <= gx < cols and y < top[gx]:
                if (gx, y) not in seen:
                    seen.add((gx, y)); now.append(gx)
                nxt.append((x + v + lean, v))
        depth = (y - 3) / (ground - 3)
        if y > 8 and depth < .8 and (y - 3) % 4 == 0:
            split = []
            for (x, v) in nxt:
                k = rnd.uniform(.03, .3) * spread
                split += [(x, v * .8 - k), (x, v * .8 + k * rnd.uniform(.4, 1))]
            nxt = split if len(split) < 70 else nxt
        levels.append((y, now)); tips = nxt; y += 1
        if not tips: break
    for i, (yy, xs) in enumerate(levels):
        depth = i / len(levels)
        # se adelgaza con la profundidad: menos pixeles, como la cascada real que se frena
        keep = [x for x in xs if (len(xs) < 5 or rnd.random() < .82 - .42 * depth) and not (x * P < quiet[0] and yy * P < quiet[1])]
        col = c["ray"] if yy < 9 else c["part"][min(3, int(depth * 4))]
        s = P - 1 if yy < 9 else P - 2
        out.append(f'<g class="in" style="animation-delay:{700 + i * 38}ms">' + "".join(r(x * P, yy * P, s, s, col) for x in keep) + "</g>")
    # cerros con casas
    for layer in range(3):
        for k in range(cols + 1):
            t = min(rows, top[k] + layer * 3 + round(1.5 * math.sin(k / (6 - layer) + layer * 2)))
            out.append(r(k * P, t * P, P, H - t * P, c["hills"][layer]))
            if layer < 3 and k % 3 == layer % 3 and rnd.random() < .62 and t + 2 < rows:
                hy = (t + rnd.choice([0, 1])) * P
                out.append(r(k * P, hy, P * 2, P * 2, c["house"][layer]))
                if rnd.random() < .5:
                    out.append(r(k * P + 4, hy + 4, 3, 3, c["lit"]))
    return "".join(out)


ALT = "Franco Cerda. AI for physics and simulation. Informatics engineering and MSc student, USM, Chile."
CSS = ('text{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace}'
       ".in{animation:i .12s linear backwards}@keyframes i{0%,60%{opacity:0}}"
       ".cur{animation:b 1s steps(1) 5}@keyframes b{50%{opacity:0}}"
       "@media (prefers-reduced-motion:reduce){.in,.cur{animation:none}}")


def build(theme, wide):
    c = THEMES[theme]
    if wide:
        W, H = 840, 330
        art = scene(W, H, c, cx=122, spread=1, lean=-.42, ground=43, quiet=(420, 240))
        txt = name("FRANCO", 40, 40, 8, c) + name("CERDA", 40, 112, 8, c)
        rows, fs, x, y = ["AI for physics and simulation", "Informatics engineering + MSc, USM Chile"], 16, 40, 206
    else:
        W, H = 420, 480
        art = scene(W, H, c, cx=64, spread=.42, lean=-.3, ground=66, quiet=(326, 240))
        txt = name("FRANCO", 28, 32, 8, c) + name("CERDA", 28, 104, 8, c)
        rows, fs, x, y = ["AI for physics", "and simulation"], 19, 28, 202
    txt += (f'<text x="{x}" y="{y}" font-size="{fs}" fill="{c["text"]}">' +
            f'<tspan fill="{c["prompt"]}">$</tspan> {rows[0]}</text>')
    y2 = y + round(fs * 1.6)
    cw = fs * .602
    if wide:
        txt += f'<text x="{x}" y="{y2}" font-size="{fs - 2}" fill="{c["muted"]}">{rows[1]}</text>'
        curx, cury = x + cw * (len(rows[0]) + 2.6), y
    else:
        txt += f'<text x="{x + cw * 2:.0f}" y="{y2}" font-size="{fs}" fill="{c["text"]}">{rows[1]}</text>'
        curx, cury = x + cw * (len(rows[1]) + 2.6), y2
    txt += f'<rect class="cur" x="{curx:.0f}" y="{cury - fs * .82:.0f}" width="{cw:.0f}" height="{fs}" fill="{c["prompt"]}"/>'
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{ALT}" shape-rendering="crispEdges">'
           f'<style>{CSS}</style><clipPath id="c"><rect width="{W}" height="{H}" rx="6"/></clipPath><g clip-path="url(#c)">{art}</g>{txt}'
           f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="6" fill="none" stroke="{c["line"]}" shape-rendering="auto"/></svg>')
    f = OUT / f'{theme}-{"wide" if wide else "narrow"}.svg'
    f.write_text(svg); print(f.name, len(svg) // 1024, "KB")


for t in THEMES:
    for w in (True, False):
        build(t, w)
