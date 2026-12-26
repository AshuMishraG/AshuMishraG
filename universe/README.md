# universe

Draws the pictures on my profile page from public GitHub data. Plain Python, no services in between.

| File | Picture |
|---|---|
| `galaxy.py` | every active day is a star, every year a spiral arm, today is green |
| `panel.py` | the second picture: the next two side by side, on a phone one above the other |
| `stack.py` | what I build with as a turning globe |
| `ring.py` | the last 52 weeks as a ring of towers |
| `buttons.py` | the links under the galaxy |
| `cards.py` | certificates and projects as cards, each with its own constellation |
| `core.py` | calendar, lettering, starfield, colours |
| `profile.json` | the words; a title with a date appears by itself on that day |
| `work.json` | the links, certificates and projects |
| `page.py` | writes the page itself from `work.json` |

```sh
pip install -r universe/requirements.txt
python universe/build.py --out dist            # asks GitHub for the calendar
python universe/build.py --out dist --offline  # uses the saved one
python universe/page.py                        # after a change in work.json
```

The gas of the galaxy is rendered as light (about 1.3 million particles, bloom, tone mapping) into a picture of the disk
seen from above. The SVG tilts and turns that disk, so it moves smoothly in 3D and still loads fast. Everything else is
computed vector graphics. Every picture also exists as `-still.svg`, which the
page shows to readers who asked their system for less motion.

`.github/workflows/universe.yml` redraws everything every six hours and puts it on the `output` branch.

It needs no upkeep: a new year grows a new arm, languages from my own repositories join the globe, the numbers come from
the profile page or, if that ever changes, from the API, and a failed run leaves the last good pictures online.
Lettering: [Jost](https://github.com/indestructible-type/Jost), SIL Open Font License (`font/OFL.txt`).
