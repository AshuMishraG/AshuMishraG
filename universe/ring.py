"""The last 52 weeks as a ring station: once around is a year, seven days deep, taller is busier."""
import datetime as dt
import math

from core import CORE, SAFFRON, SKY_CSS, STAR, TODAY, frame, sky, text

WEEKS = 52
FACES = [  # top, side towards the light, side away from it
    ("#1a2346", "#131a36", "#0d1229"), ("#4a63b8", "#2f4186", "#1f2c60"), ("#9a86d8", "#5d4f9c", "#3d3470"),
    ("#ffab4a", "#a8622a", "#6b3b22"), ("#ffe3b0", "#d08a3e", "#8a5228"),
]


def build(days, profile, phone=False):
    w, h = (640, 640) if phone else (1280, 600)
    cx, cy, scale = (320, 318, 262) if phone else (640, 296, 500)
    pitch = math.radians(48 if phone else 30)
    inner, outer, camera = 0.66, 1.0, 5.2
    today = dt.date.fromisoformat(max(days))
    span = [today - dt.timedelta(days=WEEKS * 7 - 1 - i) for i in range(WEEKS * 7)]
    counts = [days.get(d.isoformat(), 0) for d in span]
    top = max(counts) or 1

    def project(r, a, z):
        x, y = r * math.cos(a), r * math.sin(a)
        depth = y * math.cos(pitch) + z * math.sin(pitch)
        k = camera / (camera - depth)
        return cx + x * k * scale, cy + (y * math.sin(pitch) - z * math.cos(pitch)) * k * scale

    def poly(points):
        return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points) + "z"

    boxes = []
    begin = math.pi / 2 + 0.10  # today ends up at the front
    width = (2 * math.pi - 0.20) / WEEKS
    for i, (date, count) in enumerate(zip(span, counts)):
        week, day = divmod(i, 7)
        a0, a1 = begin + (week + .08) * width, begin + (week + .92) * width
        step = (outer - inner) / 7
        r0, r1 = inner + (day + .09) * step, inner + (day + .91) * step
        level = 0 if not count else 1 + min(3, int(3.999 * math.sqrt(count / top)))
        height = 0.012 if not count else 0.03 + 0.25 * math.sqrt(count / top)
        mid, rad = (a0 + a1) / 2, (r0 + r1) / 2
        corners = [(r0, a0), (r1, a0), (r1, a1), (r0, a1)]
        low, high = [project(r, a, 0) for r, a in corners], [project(r, a, height) for r, a in corners]
        colours = FACES[level]
        if date == today:
            colours = (TODAY, "#17a800", "#0f7000")
        parts = []
        for (p, q), normal in (((1, 2), mid), ((3, 0), mid + math.pi), ((0, 1), a0 - math.pi / 2), ((2, 3), a1 + math.pi / 2)):
            if math.sin(normal) > 0.02:  # only the sides that face us
                shade = colours[1] if math.cos(normal - 2.4) > 0 else colours[2]
                parts.append(f'<path d="{poly([low[p], low[q], high[q], high[p]])}" fill="{shade}"/>')
        parts.append(f'<path d="{poly(high)}" fill="{colours[0]}"/>')
        if count:
            parts.append(f'<path class="run" style="animation-delay:{3 + week * .16:.2f}s" d="{poly(high)}" fill="#fff"/>')
        rise = f' class="up" style="animation-delay:{0.2 + week * .035:.2f}s"' if count else ""
        boxes.append((rad * math.sin(mid), f'<g{rise}>{"".join(parts)}</g>'))
    boxes.sort(key=lambda b: b[0])
    months, seen = [], set()
    for i in range(0, WEEKS * 7, 7):
        key = (span[i + 6].year, span[i + 6].month)
        if key not in seen:
            seen.add(key)
            if 0 < i / 7 < WEEKS - 2:
                a = begin + (i / 7 + .5) * width
                x, y = project(1.10 if math.sin(a) > -.12 else .575, a, 0)  # behind the ring they would be hidden, so they move inside
                months.append(text(span[i + 6].strftime("%b"), x, y + 7, 21 if phone else 20, 450, .02, "middle"))
    active, total = sum(1 for c in counts if c), sum(counts)
    size = 70 if phone else 84
    css = SKY_CSS + ("@keyframes up{from{transform:scaleY(0)}}.up{transform-box:fill-box;transform-origin:50% 100%;animation:up .8s cubic-bezier(.2,1.3,.4,1) both}"
                     "@keyframes run{0%,7%,100%{opacity:0}2%{opacity:.8}}.run{opacity:0;animation:run 13s linear infinite}")
    defs = f'<radialGradient id="hub"><stop offset="0" stop-color="{SAFFRON}" stop-opacity=".26"/><stop offset="1" stop-color="{SAFFRON}" stop-opacity="0"/></radialGradient>'
    hub = cy + (12 if phone else 8)
    body = (f'{sky(w, h, 31, 220 if phone else 360)}<ellipse cx="{cx}" cy="{cy}" rx="{scale * .8:.0f}" ry="{scale * .8 * math.sin(pitch):.0f}" fill="url(#hub)"/>'
            f'<path d="{"".join(months)}" fill="{STAR}" opacity=".62"/>{"".join(b for _, b in boxes)}'
            f'<path d="{text(f"{total:,}", cx, hub, size, 600, 0, "middle")}" fill="{CORE}"/>'
            f'<path d="{text("contributions in 52 weeks", cx, hub + 32, 22 if phone else 24, 450, .01, "middle")}" fill="{STAR}" opacity=".9"/>')
    title = f"The last 52 weeks as a ring of towers: {total:,} contributions on {active} active days"
    return frame(w, h, title, css, defs, body)
