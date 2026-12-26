"""The hero: a galaxy with one spiral arm per year, in which every active day is a star.

The gas and dust are rendered here as light (particles, bloom, tone mapping) into a picture of the disk seen
from above. The SVG then tilts and turns that disk, so it moves smoothly in real 3D at a few hundred kilobytes.
"""
import base64
import datetime as dt
import io
import math
import random

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

from core import CORE, SAFFRON, SKY_CSS, STAR, TODAY, dots, frame, sky, text

GOLDEN = math.pi * (3 - math.sqrt(5))
R0, R1, SWEEP = 0.075, 0.93, 4.7
LETTERS = {  # MONK, drawn as constellations: stars and the lines between them, on a 10 x 14 grid
    "M": ([(0, 14), (0.6, 6.5), (0, 0), (5.2, 7.6), (10, 0.4), (9.6, 7), (10.4, 14)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6)]),
    "O": ([(4.6, 0), (9.2, 3.4), (9.8, 9.4), (5.6, 14), (0.8, 11), (0, 4.4)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)]),
    "N": ([(0.4, 14), (0, 6), (0.5, 0), (5.1, 7.3), (9.4, 13.6), (9.9, 6.4), (9.3, 0.2)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6)]),
    "K": ([(0, 0), (0.5, 7.4), (0, 14), (4.6, 5.0), (8.8, 0.3), (5.4, 9.2), (9.4, 14)], [(0, 1), (1, 2), (1, 3), (3, 4), (1, 5), (5, 6)]),
}


def arm(index, t):
    """Radius and angle on a year's arm; t runs from 0 (1 January) to 1 (31 December)."""
    return R0 * (R1 / R0) ** t, index * GOLDEN + SWEEP * t


def day_position(day):
    date = dt.date.fromisoformat(day)
    length = 366 if date.year % 4 == 0 else 365
    t = 0.16 + 0.84 * (date.timetuple().tm_yday - 1) / (length - 1)
    r, a = arm(date.year - 2022, t)
    rnd = random.Random(day)
    r += rnd.gauss(0, 0.017) * (0.4 + r)
    a += rnd.gauss(0, 0.035)
    return r * math.cos(a), r * math.sin(a), rnd.gauss(0, 1)


def _noise(size, rng):
    out = np.zeros((size, size), np.float32)
    for sigma, weight in ((size / 14, 1.0), (size / 34, 0.7), (size / 90, 0.45)):
        layer = gaussian_filter(rng.standard_normal((size, size)).astype(np.float32), sigma, mode="wrap")
        out += weight * layer / layer.std()
    return (out - out.min()) / (out.max() - out.min())


def render_disk(days, size):
    rng = np.random.default_rng(7)
    years = sorted({int(d[:4]) for d in days})
    share = {y: sum(n for d, n in days.items() if d.startswith(str(y))) for y in years}
    top = max(share.values()) or 1
    light = np.zeros((size * size, 3), np.float32)

    def splat(x, y, colour, power):
        px, py = ((x + 1) / 2 * size).astype(int), ((y + 1) / 2 * size).astype(int)
        ok = (px >= 0) & (px < size) & (py >= 0) & (py < size)
        at = py[ok] * size + px[ok]
        for c in range(3):
            light[:, c] += np.bincount(at, (colour[ok, c] * power[ok]), size * size)

    def tint(r):
        warm, pale, blue = np.array([1, 0.62, 0.27]), np.array([1, 0.88, 0.76]), np.array([0.42, 0.58, 1.0])
        a = np.clip(r / 0.34, 0, 1)[:, None]
        b = np.clip((r - 0.30) / 0.45, 0, 1)[:, None]
        return (warm * (1 - a) + pale * a) * (1 - b) + blue * b

    for i, year in enumerate(years):
        weight = 0.34 + 0.66 * math.sqrt(share[year] / top)
        n = int(230_000 * weight)
        t = rng.beta(1.25, 1.35, n)
        r, a = arm(i, t)
        r = r + rng.normal(0, 1, n) * (0.014 + 0.052 * r) * rng.choice([0.45, 1.1, 2.6], n, p=[0.36, 0.42, 0.22])
        a = a + rng.normal(0, 0.10, n)
        colour = tint(r)
        rosy = rng.random(n) < 0.05
        colour[rosy] = [1.0, 0.36, 0.52]
        splat(r * np.cos(a), r * np.sin(a), colour, rng.exponential(1, n) * weight * np.where(rosy, 1.9, 0.8) * (0.75 + 2.3 * r))
    n = 130_000  # the old stars between the arms and the bulge
    r = np.abs(np.concatenate([rng.normal(0, 0.10, n // 2), rng.exponential(0.27, n // 2)]))
    a = rng.uniform(0, 2 * math.pi, n)
    splat(r * np.cos(a), r * np.sin(a), tint(r), rng.exponential(0.5, n) * np.where(r < 0.12, 0.9, 0.8))

    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size * 2 - 1
    rr, aa = np.hypot(xx, yy), np.arctan2(yy, xx)
    gas = 0.25 + 1.5 * _noise(size, rng) ** 1.6
    lane = np.zeros_like(rr)  # dark dust on the inner side of the arms
    t = np.log(np.maximum(rr, 1e-4) / R0) / math.log(R1 / R0)
    for i in range(len(years)):
        off = np.angle(np.exp(1j * (aa - i * GOLDEN - SWEEP * t - 0.24)))
        lane = np.maximum(lane, np.exp(-((off / 0.10) ** 2)))
    shade = gas * (1 - 0.62 * lane * np.clip((rr - 0.10) / 0.12, 0, 1))
    light = light.reshape(size, size, 3) * shade[..., None]

    stars = np.zeros_like(light)
    for day, count in days.items():
        if count:
            x, y, _ = day_position(day)
            px, py = int((x + 1) / 2 * size), int((y + 1) / 2 * size)
            if 0 <= px < size and 0 <= py < size:
                stars[py, px] += np.array([1.0, 0.84, 0.66]) * (3 + 3.6 * math.sqrt(count))
    k = size / 1500
    out = np.zeros_like(light)
    for c in range(3):
        out[..., c] = 0.30 * gaussian_filter(light[..., c], 0.7 * k) + 0.95 * gaussian_filter(light[..., c], 5 * k) + 0.85 * gaussian_filter(light[..., c], 20 * k)
        out[..., c] += 5.0 * gaussian_filter(stars[..., c], 3.2 * k) + 14.0 * gaussian_filter(stars[..., c], 11 * k)
    out /= np.percentile(out.max(axis=2), 99.0)
    out = 1 - np.exp(-2.6 * out ** 0.86)
    alpha = out.max(axis=2)
    alpha *= np.clip((1.0 - rr) / 0.10, 0, 1)
    rgb = out / np.maximum(out.max(axis=2, keepdims=True), 1e-4)
    image = np.dstack([rgb * 255, alpha * 255]).clip(0, 255).astype(np.uint8)
    buffer = io.BytesIO()
    Image.fromarray(image, "RGBA").save(buffer, "WEBP", quality=60, alpha_quality=70, method=5)
    return base64.b64encode(buffer.getvalue()).decode()


def constellation(x, y, unit, gap):
    lines, stars, step = [], [], 0
    for letter in "MONK":
        points, edges = LETTERS[letter]
        at = [(x + px * unit, y + py * unit) for px, py in points]
        for a, b in edges:
            (ax, ay), (bx, by) = at[a], at[b]
            lines.append(f'<path class="ln" pathLength="1" style="animation-delay:{0.35 + step * 0.09:.2f}s" d="M{ax:.1f} {ay:.1f}L{bx:.1f} {by:.1f}"/>')
            step += 1
        stars += at
        x += 10 * unit + gap
    big, small = stars[::3], [p for i, p in enumerate(stars) if i % 3]
    return (f'<g fill="none" stroke-linecap="round"><g stroke="{SAFFRON}" stroke-width="1.6" opacity=".75">{"".join(lines)}</g>'
            f'<path d="{dots(stars)}" stroke="{SAFFRON}" stroke-width="{unit * 1.5:.1f}" opacity=".22"/>'
            f'<path class="tw1" d="{dots(small)}" stroke="{STAR}" stroke-width="{unit * .55:.1f}"/>'
            f'<path d="{dots(big)}" stroke="#fff" stroke-width="{unit * .85:.1f}"/></g>')


CSS = SKY_CSS + (
    "@keyframes spin{to{transform:rotate(-360deg)}}.spin{animation:spin 150s linear infinite}"
    "@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}"
    ".ln{stroke-dasharray:1;animation:draw .5s ease-out both}"
    "@keyframes beat{50%{opacity:.03}}.beat{animation:beat 2.4s ease-in-out infinite}"
    "@keyframes fly{0%,86%{stroke-dashoffset:1.2;opacity:0}88%{opacity:1}97%{opacity:.9}100%{stroke-dashoffset:-1;opacity:0}}"
    ".fly{stroke-dasharray:.22 3;animation:fly 13s ease-in infinite}.fly2{animation-duration:19s;animation-delay:-7s}"
)


def build(days, profile, phone=False):
    w, h = (640, 700) if phone else (1280, 436)
    cx, cy, radius, tilt, roll = (325, 450, 380, 0.46, -14) if phone else (850, 238, 545, 0.385, -11)
    disk = render_disk(days, 1000 if phone else 1500)
    levels = {-2: [], -1: [], 0: [], 1: [], 2: []}
    today = max(days)
    for day, count in days.items():
        if count and day != today:
            x, y, z = day_position(day)
            levels[max(-2, min(2, round(z)))].append((x * radius, y * radius, count))
    layers = []
    for z, stars in sorted(levels.items()):
        groups = {}
        for x, y, count in stars:
            groups.setdefault(0 if count < 5 else 1 if count < 20 else 2, []).append((x, y))
        paths = "".join(f'<path d="{dots(p)}" stroke="{[STAR, CORE, "#fff"][g]}" stroke-width="{[1.5, 2.3, 3.4][g] * (0.9 if phone else 1)}" vector-effect="non-scaling-stroke"/>'
                        for g, p in sorted(groups.items()))
        layers.append(f'<g transform="translate({cx} {cy - z * 7}) rotate({roll}) scale(1 {tilt})"><g class="spin">{paths}</g></g>')
    tx, ty, _ = day_position(today)
    now = f"M{tx * radius:.1f} {ty * radius:.1f}h0"
    green = (f'<g transform="translate({cx} {cy}) rotate({roll}) scale(1 {tilt})"><g class="spin" stroke="{TODAY}">'
             + "".join(f'<path class="beat" d="{now}" stroke-width="{s}" opacity="{o}" vector-effect="non-scaling-stroke"/>' for s, o in ((44, .07), (32, .10), (22, .16), (14, .30)))
             + f'<path d="{now}" stroke-width="7" vector-effect="non-scaling-stroke"/><path d="{now}" stroke="#fff" stroke-width="3" vector-effect="non-scaling-stroke"/></g></g>')
    defs = (f'<radialGradient id="core"><stop offset="0" stop-color="#fff6e2"/><stop offset=".16" stop-color="{CORE}" stop-opacity=".85"/>'
            f'<stop offset=".45" stop-color="{SAFFRON}" stop-opacity=".28"/><stop offset="1" stop-color="{SAFFRON}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="#05070f" stop-opacity=".85"/><stop offset="1" stop-color="#05070f" stop-opacity="0"/></linearGradient>')
    body = [sky(w, h, 3, 260 if phone else 420),
            f'<g transform="translate({cx} {cy}) rotate({roll}) scale(1 {tilt})"><g class="spin"><image href="data:image/webp;base64,{disk}" '
            f'x="{-radius}" y="{-radius}" width="{2 * radius}" height="{2 * radius}"/></g></g>',
            f'<g stroke-linecap="round" fill="none">{"".join(layers[:3])}</g>',
            f'<ellipse cx="{cx}" cy="{cy}" rx="{radius * .27:.0f}" ry="{radius * .19:.0f}" fill="url(#core)" transform="rotate({roll} {cx} {cy})"/>',
            f'<g stroke-linecap="round" fill="none">{"".join(layers[3:])}{green}</g>',
            f'<g fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round"><path class="fly" pathLength="1" d="M{w * .95:.0f} {h * .04:.0f}L{w * .55:.0f} {h * .30:.0f}"/>'
            f'<path class="fly fly2" pathLength="1" d="M{w * .60:.0f} {h * .02:.0f}L{w * .28:.0f} {h * .22:.0f}"/></g>']
    total, active = sum(days.values()), sum(1 for n in days.values() if n)
    facts = [f"{total:,} contributions on {active:,} days", "Every active day is a star, every year an arm"]
    if phone:
        body += [constellation(118, 40, 7.4, 36), f'<path d="{text(profile["name"], 320, 196, 50, 500, anchor="middle")}" fill="{STAR}"/>',
                 f'<path d="{text(profile["line"], 320, 234, 27, 400, .02, "middle")}" fill="{SAFFRON}"/>',
                 f'<path d="{text(facts[0], 320, 644, 25, 500, .01, "middle")}{text(facts[1], 320, 677, 25, 400, .01, "middle")}" fill="{STAR}" opacity=".86"/>']
    else:
        body += [f'<rect width="620" height="{h}" fill="url(#fade)"/>', constellation(72, 38, 7.8, 36),
                 f'<path d="{text(profile["name"], 68, 214, 58, 500)}" fill="{STAR}"/>', f'<path d="{text(profile["line"], 71, 255, 28, 400, .02)}" fill="{SAFFRON}"/>',
                 f'<path d="{text(facts[0], 71, 366, 23, 500, .01)}{text("Every active day is a star", 71, 397, 23, 400, .01)}" fill="{STAR}" opacity=".86"/>']
    title = f"{profile['name']}, Engineer Monk: a turning galaxy in which every active day on GitHub is a star ({facts[0]})"
    return frame(w, h, title, CSS, defs, "".join(body), (cx / w, cy / h))
