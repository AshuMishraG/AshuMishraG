"""Draws every picture of the profile page.  python universe/build.py --out dist  [--offline]"""
import argparse
import pathlib
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor

import buttons
import cards
import galaxy
import panel
from core import CALM, STILL, load_days, load_profile

PARTS = {"galaxy": galaxy, "panel": panel}
LIMIT = 900_000


def draw(job):
    name, phone, days, profile = job
    svg = PARTS[name].build(days, profile, phone)
    root = ET.fromstring(svg)  # a broken picture must stop the job, the old ones then simply stay online
    links = [v for e in root.iter() for k, v in e.attrib.items() if k.endswith("href") and not v.startswith("data:")]
    if links or len(svg) > LIMIT:
        raise SystemExit(f"{name}: {len(svg)} bytes, outside links {links}")
    return f"{name}{'-phone' if phone else ''}.svg", svg


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--out", default="dist")
    args.add_argument("--offline", action="store_true", help="use the saved calendar instead of asking GitHub")
    args = args.parse_args()
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    days, profile = load_days(args.offline), load_profile(args.offline)
    with ProcessPoolExecutor() as pool:
        for name, svg in pool.map(draw, [(n, p, days, profile) for n in PARTS for p in (False, True)]):
            (out / name).write_text(svg)
            (out / name.replace(".svg", "-still.svg")).write_text(svg.replace(CALM, STILL))
            print(f"{name:20} {len(svg) / 1024:6.0f} KB")
    for name, svg in {**buttons.build(), **cards.build()}.items():
        ET.fromstring(svg)
        (out / name).write_text(svg)
    print(f"{sum(days.values()):,} contributions, {sum(1 for n in days.values() if n)} active days, up to {max(days)}")
