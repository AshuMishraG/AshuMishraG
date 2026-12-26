"""The career as an orrery: every workplace is a world, the oldest closest to the sun, the current one outermost."""
import math

from core import CORE, INK, SAFFRON, SKY_CSS, STAR, frame, sky, text_on_ellipse

LOOKS = {  # base, light band, dark band, atmosphere
    "rock": ("#8d8577", "#b9ae9a", "#5d574e", "#cbbfa8"),
    "violet": ("#7b5bd6", "#b49af5", "#4a2fa0", "#c3b0ff"),
    "amber": ("#d98a35", "#ffd08a", "#94531b", "#ffc77d"),
    "teal": ("#1f9e9a", "#7fe3d4", "#0d5f68", "#8ff0e2"),
    "red": ("#d2362f", "#ff9a85", "#861a1c", "#ffb0a0"),
    "earth": ("#2b74d8", "#eaf6ff", "#2f9a5c", "#9fd0ff"),
}
STEPS = 60


def planet(i, look, size):
    base, light, dark, air = LOOKS[look]
    r, wide = size, size * 4
    marks = []
    if look in ("amber", "teal", "violet"):  # gas worlds: bands with storms
        for k, (y, t, c, o) in enumerate([(-.62, .16, light, .55), (-.28, .22, dark, .55), (.08, .16, light, .7), (.40, .24, dark, .5), (.74, .14, light, .4)]):
            marks.append(f'<rect x="{-wide / 2:.1f}" y="{(y - t / 2) * r:.1f}" width="{wide * 1.5:.1f}" height="{t * r:.1f}" fill="{c}" opacity="{o}"/>')
        for x in (-wide / 2, 0, wide / 2):
            marks.append(f'<ellipse cx="{x + r * .3:.1f}" cy="{r * .24:.1f}" rx="{r * .34:.1f}" ry="{r * .15:.1f}" fill="{light}" opacity=".9"/>')
    else:  # solid worlds: land and craters, repeated so that the surface can scroll forever
        spots = [(-.55, -.35, .42, .24), (.25, .10, .50, .30), (-.20, .55, .36, .18), (.75, -.50, .30, .18), (1.15, .42, .34, .22), (-.95, .20, .26, .20)]
        for shift in (-wide / 2, 0, wide / 2):
            for k, (x, y, a, b) in enumerate(spots):
                marks.append(f'<ellipse cx="{shift + x * r:.1f}" cy="{y * r:.1f}" rx="{a * r:.1f}" ry="{b * r:.1f}" fill="{dark if k % 3 else light}" opacity="{.75 if k % 3 else .6}"/>')
        if look == "earth":
            for shift in (-wide / 2, 0, wide / 2):
                marks.append(f'<path d="M{shift - r:.1f} {-r * .15:.1f}q{r * .5:.1f} {-r * .25:.1f} {r:.1f} 0t{r * .8:.1f} {r * .1:.1f}" stroke="#fff" stroke-width="{r * .13:.1f}" stroke-linecap="round" fill="none" opacity=".75"/>')
    ring_back = ring_front = ""
    if look == "red":
        shape = f'rx="{r * 1.85:.1f}" ry="{r * .55:.1f}" fill="none" stroke="{light}"'
        ring_back = f'<g transform="rotate(-18)"><ellipse {shape} stroke-width="{r * .24:.1f}" opacity=".45"/></g>'
        ring_front = f'<g transform="rotate(-18)"><path d="M{-r * 1.85:.1f} 0a{r * 1.85:.1f} {r * .55:.1f} 0 0 0 {r * 3.7:.1f} 0" fill="none" stroke="{light}" stroke-width="{r * .24:.1f}" opacity=".85"/></g>'
    return (f'<circle r="{r * 1.35:.1f}" fill="{air}" opacity=".10"/><circle r="{r * 1.14:.1f}" fill="{air}" opacity=".16"/>{ring_back}'
            f'<g clip-path="url(#ball{i})"><circle r="{r}" fill="{base}"/><g class="turn{i}">{"".join(marks)}</g>'
            f'<g class="lit{i}"><circle r="{r * 1.02:.1f}" fill="url(#night)"/></g></g>{ring_front}')


def build(days, profile, phone=False):
    w, h = (640, 760) if phone else (1280, 640)
    cx, cy = w / 2, (352 if phone else 306)
    worlds = profile["worlds"]
    n = len(worlds)
    if phone:
        orbits = [(98 + i * 193 / (n - 1), 84 + i * 229 / (n - 1)) for i in range(n)]
        sizes, letters, sun = [10, 13, 18, 15, 19, 22], 24, 36
    else:
        orbits = [(158 + i * 432 / (n - 1), 78 + i * 201 / (n - 1)) for i in range(n)]
        sizes, letters, sun = [13, 18, 27, 21, 27, 30], 25, 42
    css, defs, rings, names, back, front = [SKY_CSS], [], [], [], [], []
    defs.append(f'<radialGradient id="sun"><stop offset="0" stop-color="#fffaf0"/><stop offset=".3" stop-color="{CORE}"/><stop offset="1" stop-color="{SAFFRON}"/></radialGradient>'
                f'<radialGradient id="corona"><stop offset="0" stop-color="{SAFFRON}" stop-opacity=".60"/><stop offset=".35" stop-color="{SAFFRON}" stop-opacity=".20"/><stop offset="1" stop-color="{SAFFRON}" stop-opacity="0"/></radialGradient>'
                f'<linearGradient id="night" x1="0" x2="1"><stop offset=".30" stop-color="{INK}" stop-opacity="0"/><stop offset=".72" stop-color="{INK}" stop-opacity=".82"/><stop offset="1" stop-color="{INK}" stop-opacity=".95"/></linearGradient>')
    css.append("@keyframes glow{50%{transform:scale(1.10)}}.glow{animation:glow 6s ease-in-out infinite}")
    for i, (world, (rx, ry), size) in enumerate(zip(worlds, orbits, sizes)):
        period = 26 * (1 + i * 0.55) ** 1.25
        start = (0.62 + i * 2.399963) % (2 * math.pi)
        move, light, near = [], [], []
        for s in range(STEPS + 1):
            a = start + 2 * math.pi * s / STEPS
            depth = math.sin(a)
            x, y, k = rx * math.cos(a), ry * depth, 1 + 0.24 * depth
            pc = f"{100 * s / STEPS:.2f}%".replace(".00", "")
            move.append(f"{pc}{{transform:translate({x:.1f}px,{y:.1f}px) scale({k:.3f})}}")
            light.append(math.degrees(math.atan2(y, x)))
            near.append(depth >= 0)
        turned, extra = [], 0  # keep the angle growing, so the shadow never spins backwards
        for s, d in enumerate(light):
            if s and d + extra < turned[-1] - 180:
                extra += 360
            turned.append(d + extra)
        css.append(f"@keyframes go{i}{{{''.join(move)}}}.go{i}{{animation:go{i} {period:.1f}s linear infinite;transform:translate({rx * math.cos(start):.1f}px,{ry * math.sin(start):.1f}px)}}")
        css.append(f"@keyframes lit{i}{{{''.join(f'{100 * s / STEPS:.2f}%{{transform:rotate({d:.1f}deg)}}' for s, d in enumerate(turned) if s % 3 == 0)}}}.lit{i}{{animation:lit{i} {period:.1f}s linear infinite}}")
        css.append(f"@keyframes turn{i}{{to{{transform:translateX({size * 2}px)}}}}.turn{i}{{animation:turn{i} {7 + 2 * i}s linear infinite}}")
        # the same world is drawn behind and in front of the sun; each copy is only visible on its half of the orbit
        flips = "".join(f"{100 * s / STEPS:.2f}%{{opacity:{int(v)}}}" for s, v in enumerate(near) if s == 0 or s == STEPS or v != near[s - 1])
        anti = flips.replace("opacity:1", "opacity:x").replace("opacity:0", "opacity:1").replace("opacity:x", "opacity:0")
        css.append(f"@keyframes f{i}{{{flips}}}@keyframes b{i}{{{anti}}}.f{i}{{animation:f{i} {period:.1f}s step-end infinite;opacity:{int(near[0])}}}.b{i}{{animation:b{i} {period:.1f}s step-end infinite;opacity:{int(not near[0])}}}")
        defs.append(f'<clipPath id="ball{i}"><circle r="{size}"/></clipPath>')
        ball = planet(i, world["look"], size)
        back.append(f'<g class="b{i}"><g class="go{i}">{ball}</g></g>')
        front.append(f'<g class="f{i}"><g class="go{i}">{ball}</g></g>')
        live = i == n - 1  # the newest place
        rings.append(f'<ellipse rx="{rx:.1f}" ry="{ry:.1f}" fill="none" stroke="{SAFFRON if live else STAR}" stroke-width="{1.6 if live else 1.1}" opacity="{.55 if live else .25}"/>')
        label = world["name"]
        lean = 0 if phone or i == 0 else (0.16 if i % 2 else -0.16)
        d = text_on_ellipse(label, 0, 0, rx, ry, math.pi / 2 + lean, letters if i or phone else 20, 500, .05, lift=letters * .34)
        names.append(f'<path d="{d}" fill="none" stroke="#080b18" stroke-width="13" stroke-linejoin="round"/><path d="{d}" fill="{CORE if live else STAR}" opacity="{1 if live else .8}"/>')
    glow = f'<g class="glow"><circle r="{sun * 4.2:.0f}" fill="url(#corona)"/></g><circle r="{sun}" fill="url(#sun)"/>'
    body = f'{sky(w, h, 11, 230 if phone else 380)}<g transform="translate({cx} {cy})">{"".join(rings)}{"".join(names)}{"".join(back)}{glow}{"".join(front)}</g>'
    title = "Career as an orrery, from the sun outwards: " + ", ".join(x["name"] for x in worlds)
    return frame(w, h, title, "".join(css), "".join(defs), body, (.5, cy / h))
