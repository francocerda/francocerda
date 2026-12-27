"""Genera la escena pixel del perfil: 2 temas x 2 anchos.
Uso: uv run --with fonttools --with brotli tools/build.py (lee Mona Sans del repo del portafolio, al lado)"""
import math, random
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

OUT = Path(__file__).resolve().parent.parent / "assets"
FONT = {
    "F": "11111 1.... 1.... 1111. 1.... 1.... 1....", "R": "1111. 1...1 1...1 1111. 1.1.. 1..1. 1...1",
    "A": ".111. 1...1 1...1 11111 1...1 1...1 1...1", "N": "1...1 11..1 11..1 1.1.1 1..11 1..11 1...1",
    "C": ".1111 1.... 1.... 1.... 1.... 1.... .1111", "O": ".111. 1...1 1...1 1...1 1...1 1...1 .111.",
    "E": "11111 1.... 1.... 1111. 1.... 1.... 11111", "D": "1111. 1...1 1...1 1...1 1...1 1...1 1111.",
}
THEMES = {
    "dark": dict(sky=["#050b1e", "#081330", "#0b1a3e"], hills=["#142a55", "#0f2147"], ground="#081029", tank="#2a3f6b", lit="#f0c674", ember="#8f7447",
                 star="#5b7fb0", ray="#eaf1ff", part=["#cfe4ff", "#a9d6ff", "#79b4f5", "#5a96e0"], name=["#eaf1ff", "#a9d6ff"],
                 text="#eaf1ff", muted="#a9b8d6", line="#1c2c50"),
    "light": dict(sky=["#b9d7f6", "#cfe4fa", "#e3effc"], hills=["#c3d8ef", "#b2cbe7"], ground="#dbe8f6", tank="#9db7d8", lit="#d98200", ember="#e2b46a",
                  star="#eef6ff", ray="#0b2a5c", part=["#0b2a5c", "#14488f", "#1f62b8", "#3a7fd6"], name=["#0b2a5c", "#14488f"],
                  text="#0b1f45", muted="#3d5378", line="#b2cbe7"),
}
MONA = OUT.parent.parent / "francocerda.github.io/assets/fonts/mona-sans.woff2"
FONTS = {}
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


def mona(text, x, y, size, fill, wght):
    """Texto como contornos: GitHub no deja cargar la fuente dentro del SVG."""
    if wght not in FONTS:
        f = TTFont(MONA); axes = {t.axisTag: t.defaultValue for t in f["fvar"].axes}
        FONTS[wght] = instantiateVariableFont(f, axes | {"wght": wght})
    f = FONTS[wght]; gs, cmap, k = f.getGlyphSet(), f.getBestCmap(), size / f["head"].unitsPerEm
    pen = SVGPathPen(gs, lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for ch in text:
        g = cmap[ord(ch)]
        gs[g].draw(TransformPen(pen, (k, 0, 0, -k, x, y))); x += gs[g].width * k
    return f'<path fill="{fill}" shape-rendering="auto" d="{pen.getCommands()}"/>', x


def scene(W, H, c, cx, spread, lean, hill, field, quiet):
    """Cielo, cerros, suelo con detectores y la cascada delante. Todo en celdas de P."""
    rnd = random.Random(8)
    cols, rows = W // P, H // P
    band = hill // 3
    out = [r(0, band * i * P, W, H, col) for i, col in enumerate(c["sky"])]
    for i in (1, 2):  # tramado entre franjas de cielo
        for dy, step in ((-4, 8), (-3, 4), (-2, 4), (-1, 2)):
            for x in range((dy % 2) * step // 2, cols, step):
                out.append(r(x * P, (band * i + dy) * P, P, P, c["sky"][i]))
    for _ in range(W // 20):
        x, y = rnd.randrange(cols), rnd.randrange(1, hill - 4)
        if not (x * P < quiet[0] and y * P < quiet[1]):
            out.append(r(x * P, y * P, 2, 2, c["star"]))
    for layer in range(2):
        for k in range(cols + 1):
            t = round(hill + layer * 3 + 2.4 * math.sin(k / 13 + 1.2 + layer * 2) + 1.2 * math.sin(k / 5.1 + layer))
            out.append(r(k * P, t * P, P, H - t * P, c["hills"][layer]))
    out.append(r(0, (field - 1) * P, W, H, c["ground"]))
    # cascada: un rayo entra y se divide; cada nivel aparece un paso despues
    tips, levels, hits, y = [(cx, 0.0)], [], [], 2
    while y < field + 3:
        now, nxt = sorted({round(x) for x, _ in tips if 0 <= round(x) < cols}), [(x + v + lean, v) for x, v in tips]
        depth = (y - 2) / (field - 2)
        if y > 8 and depth < .8 and (y - 2) % 5 == 0:
            split = []
            for (x, v) in nxt:
                k = rnd.uniform(.04, .3) * spread
                split += [(x, v * .8 - k), (x, v * .8 + k * rnd.uniform(.4, 1))]
            nxt = split if len(split) < 70 else nxt
        levels.append((y, now)); hits = now; tips = nxt; y += 1
    for i, (yy, xs) in enumerate(levels):
        depth = i / len(levels)
        keep = [x for x in xs if len(xs) < 5 or rnd.random() < .82 - .42 * depth]
        col = c["ray"] if yy < 9 else c["part"][min(3, int(depth * 4))]
        s = P - 1 if yy < 9 else P - 2
        if yy < field:
            out.append(f'<g class="in" style="animation-delay:{300 + i * 30}ms">' + "".join(r(x * P, yy * P, s, s, col) for x in keep) + "</g>")
    # detectores: filas en perspectiva; se encienden desde donde cae la cascada
    mid, wide = sum(hits) / len(hits) * P, max(60, (hits[-1] - hits[0]) * P * .62)
    land, rings, yy, j = 300 + len(levels) * 30, {}, field * P, 0
    while yy + 3 + j < H - 3:
        w, h = 8 + j * 3, 3 + j
        gap = w + 7 + j * 2
        x = (W / 2 - (W // gap // 2 + 1) * gap) + (gap / 2 if j % 2 else 0)
        while x < W:
            out.append(r(round(x), yy, w, h, c["tank"]))
            d = math.hypot((x + w / 2 - mid) / wide, (yy - field * P - (H - field * P) * .35) / (H - field * P) * .9)
            if d < 1 and rnd.random() < 1.25 - d * .8:
                rings.setdefault(int(d * 6), []).append(r(round(x), yy, w, h, c["lit"] if d < .55 else c["ember"]))
            x += gap
        yy += h + 6 + j; j += 1
    for k, cells in sorted(rings.items()):
        out.append(f'<g class="in" style="animation-delay:{land + k * 90}ms">{"".join(cells)}</g>')
    return "".join(out)


ALT = "Franco Cerda. AI and simulation for physics. Informatics engineering and MSc student, USM, Chile. A gamma ray becomes a shower of particles and lights up detectors on the ground."
CSS = (".in{animation:i .16s linear backwards}@keyframes i{0%,60%{opacity:0}}"
       "@media (prefers-reduced-motion:reduce){.in{animation:none}}")


def build(theme, wide):
    c = THEMES[theme]
    if wide:
        W, H = 840, 360
        art = scene(W, H, c, cx=112, spread=.9, lean=-.24, hill=45, field=50, quiet=(440, 240))
        txt = name("FRANCO", 40, 40, 8, c) + name("CERDA", 40, 112, 8, c)
        lines = [("AI and simulation for physics", 21, 204, "text", 560), ("Informatics engineering and MSc student, USM Chile", 14.5, 229, "muted", 440)]
        x = 40
    else:
        W, H = 420, 510
        art = scene(W, H, c, cx=64, spread=.42, lean=-.06, hill=62, field=70, quiet=(330, 300))
        txt = name("FRANCO", 28, 32, 8, c) + name("CERDA", 28, 104, 8, c)
        lines = [("AI and simulation", 23, 206, "text", 560), ("for physics", 23, 234, "text", 560),
                 ("Informatics engineering", 16.5, 268, "muted", 460), ("and MSc student, USM Chile", 16.5, 290, "muted", 460)]
        x = 28
    for t, size, y, col, wght in lines:
        txt += mona(t, x, y, size, c[col], wght)[0]
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{ALT}" shape-rendering="crispEdges">'
           f'<style>{CSS}</style><clipPath id="c"><rect width="{W}" height="{H}" rx="6"/></clipPath><g clip-path="url(#c)">{art}</g>{txt}'
           f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="6" fill="none" stroke="{c["line"]}" shape-rendering="auto"/></svg>')
    f = OUT / f'{theme}-{"wide" if wide else "narrow"}.svg'
    f.write_text(svg); print(f.name, len(svg) // 1024, "KB")


for t in THEMES:
    for w in (True, False):
        build(t, w)
