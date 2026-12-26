"""Writes the README from work.json.  python universe/page.py"""
import json
import pathlib

HERE = pathlib.Path(__file__).parent
RAW = "https://raw.githubusercontent.com/AshuMishraG/AshuMishraG/output"
WORK, STACK = json.loads((HERE / "work.json").read_text()), json.loads((HERE / "profile.json").read_text())["stack"]


def scene(name, url, alt):
    return f"""<p>
<a href="{url}">
<picture>
  <source media="(prefers-reduced-motion: reduce) and (max-width: 640px)" srcset="{RAW}/{name}-phone-still.svg">
  <source media="(prefers-reduced-motion: reduce)" srcset="{RAW}/{name}-still.svg">
  <source media="(max-width: 640px)" srcset="{RAW}/{name}-phone.svg">
  <img src="{RAW}/{name}.svg" width="100%" alt="{alt}">
</picture>
</a>
</p>
"""


def project(p, alone):
    name = f'{RAW}/project-{p["id"]}'
    return (f'<a href="{p["url"]}"><picture><source media="(max-width: 640px)" srcset="{name}-phone.svg">'
            f'<img src="{name}.svg" width="{824 if alone else 410}" alt="{p["name"]}: {p["text"]}"></picture></a>')


def certificate(c):  # no width here: the picture brings its own, so a phone gets two in a row and a desktop all four
    name = f'{RAW}/cert-{c["id"]}'
    return (f'<a href="{c["url"]}"><picture><source media="(max-width: 640px)" srcset="{name}-phone.svg">'
            f'<img src="{name}.svg" alt="{c.get("full", c["name"])}, {c["at"]}"></picture></a>')


def place(w):
    title = f'[{w["place"]}]({w["url"]}) · {w["role"]}' if "url" in w else w["place"]
    if "text" in w:
        return f'#### {title}\n\n{w["text"]}\n'
    cards = " ".join(project(p, len(w["projects"]) == 1) for p in w["projects"])
    return f'#### {title}\n\n<p align="center">{cards}</p>\n'


def build():
    buttons = " ".join(f'<a href="{url}"><img src="{RAW}/button-{name}.svg" height="40" alt="{label}"></a>' for name, label, url in WORK["links"])
    certificates = " ".join(certificate(c) for c in WORK["certificates"])
    return "\n".join([
        scene("galaxy", WORK["links"][0][2], "Ashutosh Mishra, Engineer Monk. A turning galaxy: every active day on GitHub is a star, every year a spiral arm, today is the green one."),
        f'<div align="center">\n\n{buttons}\n\nI build AI agents and the infrastructure they run on, and I stay responsible for them once they are live.\n\n</div>\n',
        scene("panel", "https://github.com/AshuMishraG?tab=repositories", f'Left, what I build with as a turning globe of words: {", ".join(STACK)}. Right, the last 52 weeks of contributions as a ring of towers, taller is busier, today is green.'),
        f'### Certificates\n\n<p align="center">{certificates}</p>\n',
        "### Projects\n",
        *(place(w) for w in WORK["work"]),
        '<div align="center"><sub>Drawn by <a href="https://github.com/AshuMishraG/AshuMishraG/tree/main/universe">my own code</a> from public data. It redraws itself every six hours.</sub></div>\n'])


if __name__ == "__main__":
    (HERE.parent / "README.md").write_text(build())
