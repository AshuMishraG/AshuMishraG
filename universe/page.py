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


def picture(url, name, alt, wide=False):
    """No width here: every picture brings its own size, a smaller one for a phone.
    A card that is alone under its company fills the row only where two others would fit beside each other."""
    row = f'<source media="(min-width: 1274px)" srcset="{RAW}/{name}-wide.svg">' if wide else ""
    return (f'<a href="{url}"><picture><source media="(max-width: 640px)" srcset="{RAW}/{name}-phone.svg">{row}'
            f'<img src="{RAW}/{name}.svg" alt="{alt}"></picture></a>')


def place(w):
    title = f'[{w["place"]}]({w["url"]}) · {w["role"]}' if "url" in w else w["place"]
    if "text" in w:
        return f'#### {title}\n\n{w["text"]}\n'
    cards = " ".join(picture(p["url"], f'project-{p["id"]}', f'{p["name"]}: {p["text"]}', len(w["projects"]) == 1) for p in w["projects"])
    return f'#### {title}\n\n<p align="center">{cards}</p>\n'


def build():
    buttons = " ".join(picture(url, f"button-{name}", label) for name, label, url in WORK["links"])
    certificates = " ".join(picture(c["url"], f'cert-{c["id"]}', f'{c.get("full", c["name"])}, {c["at"]}') for c in WORK["certificates"])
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
