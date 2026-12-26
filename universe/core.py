"""Shared pieces: the palette, the public contribution calendar, lettering as outlines, the sky."""
import datetime as dt
import functools
import json
import math
import os
import pathlib
import random
import re
import urllib.request

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = pathlib.Path(__file__).parent
USER = "AshuMishraG"
FIRST_YEAR = 2022

INK, DEEP = "#05070f", "#0d1226"
SAFFRON, CORE = "#ffa53a", "#ffe9c4"
STAR, DUST = "#f4efe4", "#8ea2d6"
TODAY = "#26ff00"


# ---------------------------------------------------------------- data
def _year(year):
    """One year exactly as every visitor sees it, so nothing private can end up in a picture."""
    url = f"https://github.com/users/{USER}/contributions?from={year}-01-01&to={year}-12-31"
    req = urllib.request.Request(url, headers={"X-Requested-With": "XMLHttpRequest", "User-Agent": "universe"})
    html = urllib.request.urlopen(req, timeout=40).read().decode()
    dates = {i: d for d, i in re.findall(r'data-date="([\d-]+)" id="([^"]+)"', html)}
    found = {}
    for cell, count in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>\s*(No|[\d,]+) contribution', html):
        if cell in dates:
            found[dates[cell]] = 0 if count == "No" else int(count.replace(",", ""))
    if len(found) < 365:
        raise ValueError(f"only {len(found)} days on the page")
    return found


def _ask(query, private=False):
    """GitHub's official API. The token of a workflow run sees public data only; UNIVERSE_TOKEN, a read-only key kept as a
    secret, also sees my own private repositories. Only the names of languages are ever used from there."""
    token = private and os.environ.get("UNIVERSE_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        raise ValueError("no GITHUB_TOKEN")
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query}).encode(), {"Authorization": f"bearer {token}", "User-Agent": "universe"})
    return json.loads(urllib.request.urlopen(req, timeout=40).read())["data"]["user"]


def _year_api(year):
    weeks = _ask(f'{{user(login:"{USER}"){{contributionsCollection(from:"{year}-01-01T00:00:00Z",to:"{year}-12-31T23:59:59Z")'
                 "{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}")["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {d["date"]: d["contributionCount"] for w in weeks for d in w["contributionDays"]}


def _any_year(year):
    """Two independent ways to the same numbers, so that a redesign at GitHub does not stop the page."""
    try:
        return _year(year)
    except Exception as first:
        try:
            return _year_api(year)
        except Exception as second:
            raise SystemExit(f"{year}: page: {first}; API: {second}. The old pictures stay online.") from second


NOT_ON_THE_GLOBE = {"HTML", "CSS", "SCSS", "Jupyter Notebook", "Makefile", "Dockerfile", "Batchfile", "Mako", "PowerShell", "PLpgSQL"}


def load_profile(offline=False, today=None):
    """The words of the page. Places and titles appear on their own date, languages come from my own repositories."""
    today = today or dt.date.today().isoformat()
    profile = json.loads((HERE / "profile.json").read_text())
    profile["worlds"] = [w for w in profile["worlds"] if w.get("starts", "") <= today]
    profile["line"] = max((day, line) for day, line in profile["line"].items() if day <= today)[1]
    for private in () if offline else (True, False):  # if the read-only key is missing or has run out, the public ones do
        try:
            repos = _ask(f'{{user(login:"{USER}"){{repositories(first:100,ownerAffiliations:OWNER,isFork:false,orderBy:{{field:PUSHED_AT,direction:DESC}})'
                         "{nodes{languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}", private)["repositories"]["nodes"]
            size = {}
            for edge in (e for r in repos for e in r["languages"]["edges"]):
                if edge["node"]["name"] not in NOT_ON_THE_GLOBE:
                    size[edge["node"]["name"]] = size.get(edge["node"]["name"], 0) + edge["size"]
            new = [n for n, s in size.items() if s > 0.0125 * sum(size.values()) and n not in profile["stack"]]
            profile["stack"] += new
            print("languages added from the repositories:", ", ".join(new) or "none")
            break
        except Exception as error:  # nice to have, never a reason to stop
            print("languages skipped:", error)
    return profile


def load_days(offline=False):
    cache = HERE / "data" / "days.json"
    if offline:
        days = json.loads(cache.read_text())
    else:
        days = {}
        for year in range(FIRST_YEAR, dt.date.today().year + 1):
            days.update(_any_year(year))
    today = dt.date.today().isoformat()
    days = {d: n for d, n in sorted(days.items()) if d <= today}
    if not offline:
        cache.write_text(json.dumps(days, separators=(",", ":")))
    return days


# ---------------------------------------------------------------- lettering
@functools.lru_cache(None)
def _font(weight):
    font = instantiateVariableFont(TTFont(HERE / "font" / "Jost.ttf"), {"wght": weight})
    return font, font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm


def advance(text, size, weight=500, track=0.0):
    _, glyphs, cmap, upm = _font(weight)
    return sum(glyphs[cmap[ord(c)]].width * size / upm + track * size for c in text) - track * size


def _outline(char, weight, matrix):
    _, glyphs, cmap, _ = _font(weight)
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    glyphs[cmap[ord(char)]].draw(TransformPen(pen, matrix))
    return pen.getCommands()


def text(string, x, y, size, weight=500, track=0.0, anchor="start"):
    """Text as one path: looks the same everywhere, needs no font on the reader's machine."""
    _, glyphs, cmap, upm = _font(weight)
    k = size / upm
    x -= {"start": 0, "middle": 0.5, "end": 1}[anchor] * advance(string, size, weight, track)
    out = []
    for char in string:
        out.append(_outline(char, weight, (k, 0, 0, -k, x, y)))
        x += glyphs[cmap[ord(char)]].width * k + track * size
    return "".join(out)


def text_on_ellipse(string, cx, cy, rx, ry, middle, size, weight=500, track=0.08, lift=0.0):
    """Lettering that follows the front of an orbit, like the names engraved on an orrery."""
    _, glyphs, cmap, upm = _font(weight)
    k = size / upm
    steps = [glyphs[cmap[ord(c)]].width * k + track * size for c in string]

    def speed(a):
        return math.hypot(rx * math.sin(a), ry * math.cos(a))

    angle, half = middle, sum(steps) / 2
    while half > 0:
        angle += 0.5 / speed(angle)
        half -= 0.5
    out = []
    for char, step in zip(string, steps):
        angle -= step / 2 / speed(angle)
        px, py = cx + rx * math.cos(angle), cy + ry * math.sin(angle)
        slope = math.atan2(-ry * math.cos(angle), rx * math.sin(angle))
        c, s = math.cos(slope), math.sin(slope)
        w = glyphs[cmap[ord(char)]].width * k
        ox, oy = px - c * w / 2 - s * lift, py - s * w / 2 + c * lift
        out.append(_outline(char, weight, (k * c, k * s, k * s, -k * c, ox, oy)))
        angle -= step / 2 / speed(angle)
    return "".join(out)


# ---------------------------------------------------------------- sky
def dots(points):
    """Many round dots in one path: zero-length strokes with round caps."""
    return "".join(f"M{x:.1f} {y:.1f}h0" for x, y in points)


def sky(w, h, seed, count):
    rnd = random.Random(seed)
    out = []
    for i, (share, size, alpha) in enumerate([(0.62, 1.1, 0.35), (0.28, 1.7, 0.55), (0.07, 2.4, 0.8), (0.03, 3.2, 0.95)]):
        pts = [(rnd.uniform(0, w), rnd.uniform(0, h)) for _ in range(int(count * share))]
        half = len(pts) // 2
        out.append(f'<path class="tw{i % 3}" d="{dots(pts[:half])}" stroke="{STAR}" stroke-width="{size}" opacity="{alpha}"/>')
        out.append(f'<path d="{dots(pts[half:])}" stroke="{DUST}" stroke-width="{size}" opacity="{alpha}"/>')
    return f'<g stroke-linecap="round" fill="none">{"".join(out)}</g>'


SKY_CSS = (
    "@keyframes tw{50%{opacity:.12}}"
    ".tw0{animation:tw 7s ease-in-out infinite}.tw1{animation:tw 5s ease-in-out -2s infinite}"
    ".tw2{animation:tw 9s ease-in-out -4s infinite}"
)
CALM = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
STILL = "*{animation:none!important}"  # browsers do not pass the setting on to pictures, so the page picks this version


def frame(w, h, title, css, defs, body, glow=(0.5, 0.5)):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" role="img"><title>{title}</title><style>{css}{CALM}</style><defs>'
        f'<radialGradient id="bg" cx="{glow[0]}" cy="{glow[1]}" r=".75"><stop offset="0" stop-color="{DEEP}"/>'
        f'<stop offset="1" stop-color="{INK}"/></radialGradient>'
        f'<clipPath id="card"><rect width="{w}" height="{h}" rx="20"/></clipPath>{defs}</defs>'
        f'<g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="url(#bg)"/>{body}</g></svg>'
    )
