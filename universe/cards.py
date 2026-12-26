"""Certificates and projects as cards. Each one has its own constellation, in the way MONK is written in the galaxy."""
import json

from core import CORE, DEEP, DUST, HERE, SAFFRON, STAR, TODAY, advance, dots, sky, text

WORK = json.loads((HERE / "work.json").read_text())
SIGNS = {  # lines through points in a field of 100 by 100
    "lastos": [[(12, 50), (50, 16), (88, 50)], [(24, 40), (24, 84), (76, 84), (76, 40)], [(42, 84), (42, 60), (58, 60), (58, 84)]],
    "gis": [[(50, 82), (28, 48), (31, 26), (50, 14), (69, 26), (72, 48), (50, 82)], [(50, 28), (59, 38), (50, 48), (41, 38), (50, 28)], [(30, 72), (12, 80), (50, 94), (88, 80), (70, 72)]],
    "aips": [[(32, 90), (32, 18), (88, 18)], [(32, 18), (14, 30), (14, 18), (32, 18)], [(32, 38), (52, 18)], [(74, 18), (74, 48)], [(64, 48), (84, 48), (84, 64), (64, 64), (64, 48)], [(16, 90), (50, 90)]],
    "ballons": [[(50, 10), (71, 20), (77, 40), (66, 58), (50, 66), (34, 58), (23, 40), (29, 20), (50, 10)], [(43, 28), (61, 39), (43, 50), (43, 28)], [(50, 66), (46, 80), (56, 92)]],
    "tender": [[(68, 44), (68, 26), (54, 12), (20, 12), (20, 84), (46, 84)], [(32, 32), (54, 32)], [(32, 48), (48, 48)], [(66, 52), (80, 60), (80, 76), (66, 84), (53, 76), (53, 60), (66, 52)], [(77, 80), (90, 93)]],
    "replyright": [[(12, 18), (88, 18), (88, 66), (50, 66), (32, 86), (32, 66), (12, 66), (12, 18)], [(34, 42), (46, 53), (68, 30)]],
    "bond": [[(16, 20), (84, 20), (50, 56), (16, 20)], [(50, 56), (50, 86)], [(32, 86), (68, 86)], [(58, 36), (80, 6)]],
    "support": [[(20, 56), (20, 42), (31, 22), (50, 14), (69, 22), (80, 42), (80, 56)], [(12, 54), (27, 54), (27, 76), (12, 76), (12, 54)], [(73, 54), (88, 54), (88, 76), (73, 76), (73, 54)], [(80, 76), (72, 90), (54, 92)]],
    "aligners": [[(50, 8), (84, 21), (81, 54), (50, 92), (19, 54), (16, 21), (50, 8)], [(35, 46), (47, 59), (67, 34)]],
    "nische": [[(50, 20), (92, 39), (50, 58), (8, 39), (50, 20)], [(27, 48), (27, 69), (50, 80), (73, 69), (73, 48)], [(92, 39), (92, 68)]],
    "wizearly": [[(12, 12), (12, 88), (90, 88)], [(22, 34), (38, 42), (52, 60), (66, 56), (84, 74)], [(70, 10), (86, 36), (54, 36), (70, 10)]],
    "freightx": [[(6, 26), (58, 26), (58, 70), (6, 70), (6, 26)], [(58, 40), (78, 40), (94, 56), (94, 70), (58, 70)], [(18, 70), (27, 80), (36, 70)], [(68, 70), (77, 80), (86, 70)]],
    "cortexon": [[(50, 50), (20, 22), (80, 16), (50, 50)], [(50, 50), (90, 58), (58, 90), (50, 50)], [(50, 50), (12, 68), (58, 90)]],
    "research": [[(12, 50), (68, 20), (77, 37), (21, 66), (12, 50)], [(68, 20), (81, 11), (93, 32), (77, 37)], [(46, 53), (28, 92)], [(46, 53), (64, 92)]],
    "teacher": [[(34, 30), (50, 18), (66, 30), (66, 48), (50, 60), (34, 48), (34, 30)], [(18, 92), (26, 74), (50, 66), (74, 74), (82, 92)], [(76, 34), (80, 22), (94, 22), (94, 6), (74, 6), (74, 22)]],
    "exam": [[(20, 8), (76, 8), (76, 92), (20, 92), (20, 8)], [(30, 28), (36, 35), (46, 22)], [(54, 30), (66, 30)], [(30, 52), (36, 59), (46, 46)], [(54, 54), (66, 54)], [(30, 76), (36, 83), (46, 70)], [(54, 78), (66, 78)]],
    "pumps": [[(50, 8), (75, 46), (72, 70), (50, 86), (28, 70), (25, 46), (50, 8)], [(6, 56), (36, 56), (45, 40), (55, 72), (63, 56), (94, 56)]],
    "partner": [[(50, 16), (63, 42), (50, 70), (37, 42), (50, 16)], [(63, 42), (86, 32), (78, 60), (50, 70)], [(37, 42), (14, 32), (22, 60), (50, 70)], [(12, 76), (50, 88), (88, 76)]],
    "organism": [[(27, 27), (73, 27), (73, 73), (27, 73), (27, 27)], [(50, 63), (37, 49), (42, 39), (50, 45), (58, 39), (63, 49), (50, 63)], [(40, 27), (40, 10)], [(60, 27), (60, 10)], [(40, 73), (40, 90)], [(60, 73), (60, 90)], [(27, 40), (10, 40)], [(27, 60), (10, 60)], [(73, 40), (90, 40)], [(73, 60), (90, 60)]],
    "zyrolab": [[(36, 10), (64, 10)], [(43, 10), (43, 40), (18, 82), (26, 92), (74, 92), (82, 82), (57, 40), (57, 10)], [(31, 62), (69, 62)]],
    "avatar": [[(50, 8), (86, 29), (86, 71), (50, 92), (14, 71), (14, 29), (50, 8)], [(14, 29), (50, 50), (86, 29)], [(50, 50), (50, 92)]],
    "marketing": [[(16, 42), (30, 42), (74, 16), (74, 78), (30, 58), (16, 58), (16, 42)], [(34, 60), (42, 84), (52, 84), (46, 65)], [(84, 38), (90, 47), (84, 56)]],
    "physics": [[(16, 10), (84, 10)], [(50, 10), (26, 62)], [(26, 62), (38, 74), (26, 88), (13, 74), (26, 62)], [(50, 10), (50, 72)], [(50, 10), (76, 62)]],
    "tennis": [[(20, 40), (28, 20), (48, 10), (68, 18), (76, 38), (66, 58), (46, 64), (28, 56), (20, 40)], [(40, 63), (30, 92)], [(54, 62), (46, 92)], [(30, 92), (46, 92)], [(82, 70), (90, 78), (82, 86), (74, 78), (82, 70)]],
    "claude": [[(8, 14), (92, 14), (92, 86), (8, 86), (8, 14)], [(24, 36), (42, 50), (24, 64)], [(52, 66), (76, 66)]],
    "supply": [[(50, 14), (18, 48), (30, 86), (70, 86), (82, 48), (50, 14)], [(18, 48), (82, 48)], [(50, 14), (30, 86)], [(50, 14), (70, 86)]],
    "iot": [[(32, 46), (68, 46), (68, 82), (32, 82), (32, 46)], [(34, 30), (50, 22), (66, 30)], [(22, 18), (50, 5), (78, 18)], [(32, 64), (14, 64)], [(68, 64), (86, 64)]],
    "matlab": [[(8, 62), (30, 72), (46, 46), (60, 14), (74, 50), (92, 82)], [(8, 62), (34, 50), (46, 46)], [(30, 72), (54, 62), (74, 50)]],
    "simulink": [[(8, 24), (36, 24), (36, 52), (8, 52), (8, 24)], [(64, 48), (92, 48), (92, 76), (64, 76), (64, 48)], [(36, 38), (50, 38), (50, 62), (64, 62)], [(78, 76), (78, 90), (22, 90), (22, 52)]],
}


def sign(name, x, y, size):
    k = size / 100
    lines = [[(x + a * k, y + b * k) for a, b in line] for line in SIGNS[name]]
    points = tuple(dict.fromkeys(p for line in lines for p in line))
    path = "".join("M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in line) for line in lines)
    return (f'<g fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="{path}" stroke="{SAFFRON}" stroke-width="1.3" opacity=".8"/>'
            f'<path d="{dots(points)}" stroke="{SAFFRON}" stroke-width="{size * .085:.1f}" opacity=".2"/><path d="{dots(points[1::2])}" stroke="{CORE}" stroke-width="{size * .032:.1f}"/>'
            f'<path d="{dots(points[::2])}" stroke="#fff" stroke-width="{size * .046:.1f}"/></g>')


def wrap(string, size, width, weight=400):
    lines = [""]
    for word in string.split():
        longer = f"{lines[-1]} {word}".strip()
        if lines[-1] and advance(longer, size, weight) > width:
            lines.append(word)
        else:
            lines[-1] = longer
    return lines


def card(w, h, seed, title, body, glow):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{title.replace("&", "&amp;")}</title><defs>'
            f'<linearGradient id="b" x2="1" y2="1"><stop offset="0" stop-color="#060914"/><stop offset="1" stop-color="{DEEP}"/></linearGradient>'
            f'<radialGradient id="g" gradientUnits="userSpaceOnUse" cx="{glow[0]}" cy="{glow[1]}" r="{glow[2]}"><stop offset="0" stop-color="#3a4fa8" stop-opacity=".42"/><stop offset="1" stop-color="#3a4fa8" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="e" x2="1" y2="1"><stop offset="0" stop-color="{DUST}" stop-opacity=".5"/><stop offset=".6" stop-color="{DUST}" stop-opacity=".16"/><stop offset="1" stop-color="{SAFFRON}" stop-opacity=".6"/></linearGradient>'
            f'<clipPath id="c"><rect width="{w}" height="{h}" rx="14"/></clipPath></defs>'
            f'<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="url(#b)"/><rect width="{w}" height="{h}" fill="url(#g)"/>{sky(w, h, seed, w // 7)}</g>'
            f'<rect x=".7" y=".7" width="{w - 1.4}" height="{h - 1.4}" rx="13.4" fill="none" stroke="url(#e)" stroke-width="1.3"/>{body}</svg>')


def project(p, seed, phone, wide):
    w, h, big, small, room, step = (330, 153, 24, 16.5, 214, 21) if phone else (844, 112, 25, 17, 640, 22) if wide else (420, 132, 25, 17, 272, 22)
    size = 78 if phone else 84 if wide else 96
    x, y = w - size - (16 if phone else 24), (h - size) / 2
    lines = wrap(p["text"], small, room)
    assert len(lines) <= (3 if phone else 1 if wide else 2), (p["name"], lines)
    live = {"Live": TODAY, "Website": TODAY, "Code": SAFFRON}.get(p["tag"], DUST)
    top, foot = 41, h - 17
    body = (sign(p["id"], x, y, size) + f'<path d="{text(p["name"], 20, top, big, 600)}" fill="{STAR}"/>'
            f'<path d="{"".join(text(line, 20, top + 27 + i * step, small, 400) for i, line in enumerate(lines))}" fill="{STAR}" opacity=".8"/>'
            f'<circle cx="24.5" cy="{foot - 5}" r="8" fill="{live}" opacity=".16"/><circle cx="24.5" cy="{foot - 5}" r="3.6" fill="{live}"/><path d="{text(p["tag"], 38, foot, 15, 500, .02)}" fill="{live}" opacity=".95"/>')
    return card(w, h, seed, f'{p["name"]}: {p["text"]}', body, (x + size / 2, y + size / 2, size))


def certificate(c, seed):
    w, h = 160, 188
    lines = wrap(c["name"], 15, 134)
    assert len(lines) <= 3 and max(advance(c["at"], 19.5, 600), advance(c["by"], 12.5, 400)) < 134, (c["name"], lines)
    room = advance(c.get("mark", ""), 12.5, 600) + 14
    seal = f'<rect x="{w - 12 - room:.1f}" y="13" width="{room:.1f}" height="21" rx="10.5" fill="{SAFFRON}"/><path d="{text(c["mark"], w - 19, 28, 12.5, 600, 0, "end")}" fill="#1b0f00"/>' if "mark" in c else ""
    body = (sign(c["id"], 14, 13, 54) + seal + f'<path d="{text(c["at"], 13, 95, 19.5, 600)}" fill="{SAFFRON}"/>'
            f'<path d="{"".join(text(line, 13, 116 + i * 18, 15, 400) for i, line in enumerate(lines))}" fill="{STAR}"/>'
            f'<path d="{text(c["by"], 13, h - 13, 12.5, 400)}" fill="{STAR}" opacity=".6"/>')
    return card(w, h, seed, f'{c.get("full", c["name"])}, {c["at"]}', body, (41, 40, 70))


def build():
    out = {f'cert-{c["id"]}.svg': certificate(c, 60 + i) for i, c in enumerate(WORK["certificates"])}
    every = [(p, False) for p in WORK["more"]] + [(p, len(place["projects"]) == 1) for place in WORK["work"] for p in place.get("projects", [])]
    for i, (p, alone) in enumerate(every):
        out[f'project-{p["id"]}.svg'] = project(p, 80 + i, False, alone)
        out[f'project-{p["id"]}-phone.svg'] = project(p, 80 + i, True, alone)
    return out
