"""The tech stack as a turning globe of words."""
import math

from core import DUST, SAFFRON, SKY_CSS, STAR, advance, frame, sky, text

STEPS = 40
HOT = {"Agents", "RAG", "Python", "TypeScript", "Rust", "MCP", "Evals", "AWS"}


def build(days, profile, phone=False):
    w, h = (640, 640) if phone else (1280, 560)
    cx, cy = w / 2, h / 2
    rx, ry = (232, 262) if phone else (500, 226)
    size, tilt, period = (27, 0.36, 64) if phone else (30, 0.30, 72)
    rest = [x for x in profile["stack"] if x not in HOT]
    words = rest[::2] + [x for x in profile["stack"] if x in HOT] + rest[1::2]  # the main ones sit on the equator
    n = len(words)
    css, layer, wires = [SKY_CSS], [], []
    for i, word in enumerate(words):
        lat = math.asin(1 - 2 * (i + 0.5) / n)
        lon = i * math.pi * (3 - math.sqrt(5))
        frames = []
        for s in range(STEPS + 1):
            a = lon + 2 * math.pi * s / STEPS
            x, y, z = math.cos(lat) * math.sin(a), math.sin(lat), math.cos(lat) * math.cos(a)
            y, z = y * math.cos(tilt) + z * math.sin(tilt), z * math.cos(tilt) - y * math.sin(tilt)
            near = (z + 1) / 2
            frames.append((x * rx, y * ry, 0.46 + 0.68 * near, 0.05 + 0.95 * near ** 2.4))
        css.append(f"@keyframes w{i}{{" + "".join(f"{100 * s / STEPS:g}%{{transform:translate({x:.0f}px,{y:.0f}px) scale({k:.2f});opacity:{o:.2f}}}" for s, (x, y, k, o) in enumerate(frames)) + "}")
        x, y, k, o = frames[0]
        css.append(f".w{i}{{animation:w{i} {period}s linear infinite;transform:translate({x:.0f}px,{y:.0f}px) scale({k:.2f});opacity:{o:.2f}}}")
        hot = word in HOT
        layer.append(f'<path class="w{i}" d="{text(word, 0, size * .35, size * (1.22 if hot else 1), 600 if hot else 450, 0, "middle")}" fill="{SAFFRON if hot else STAR}"/>')
    for lat in (-60, -30, 0, 30, 60):  # the globe itself, drawn as fine lines of latitude
        c, s = math.cos(math.radians(lat)), math.sin(math.radians(lat))
        wires.append(f'<ellipse cy="{s * math.cos(tilt) * ry:.1f}" rx="{c * rx:.1f}" ry="{c * math.sin(tilt) * ry:.1f}"/>')
    for m in range(6):  # and turning meridians: an ellipse whose width swings with the rotation
        css.append(f".m{m}{{animation:mer {period / 2}s linear {-m * period / 12:.1f}s infinite}}")
        wires.append(f'<ellipse class="m{m}" rx="{rx}" ry="{ry}" vector-effect="non-scaling-stroke"/>')
    css.append("@keyframes mer{" + "".join(f"{100 * s / 24:g}%{{transform:scaleX({math.cos(math.pi * s / 24):.3f})}}" for s in range(25)) + "}")
    defs = f'<radialGradient id="air"><stop offset=".55" stop-color="{DUST}" stop-opacity=".02"/><stop offset=".97" stop-color="{DUST}" stop-opacity=".13"/><stop offset="1" stop-color="{DUST}" stop-opacity="0"/></radialGradient>'
    body = (f'{sky(w, h, 23, 200 if phone else 320)}<g transform="translate({cx} {cy})"><ellipse rx="{rx * 1.03:.0f}" ry="{ry * 1.03:.0f}" fill="url(#air)"/>'
            f'<g fill="none" stroke="{DUST}" stroke-width="1" opacity=".22">{"".join(wires)}</g>{"".join(layer)}</g>')
    return frame(w, h, "Tech stack as a turning globe: " + ", ".join(words), "".join(css), defs, body)
