"""The links under the galaxy as small buttons in the same look. X and LeetCode marks: Simple Icons, CC0."""
from core import DEEP, INK, SAFFRON, STAR, TODAY, advance, sky, text

HEIGHT, ICON, SIZE = 44, 20, 20
X = "M14.234 10.162 22.977 0h-2.072l-7.591 8.824L7.251 0H.258l9.168 13.343L.258 24H2.33l8.016-9.318L16.749 24h6.993zm-2.837 3.299-.929-1.329L3.076 1.56h3.182l5.965 8.532.929 1.329 7.754 11.09h-3.182z"
LEETCODE = (
    "M13.483 0a1.374 1.374 0 0 0-.961.438L7.116 6.226l-3.854 4.126a5.266 5.266 0 0 0-1.209 2.104 5.35 5.35 0 0 0-.125.513 5.527 5.527 0 0 0 .062 2.362 5.83 5.83 0 0 0 .349 1.017 5.938 5.938 0 0 0 1.271 1.818"
    "l4.277 4.193.039.038c2.248 2.165 5.852 2.133 8.063-.074l2.396-2.392c.54-.54.54-1.414.003-1.955a1.378 1.378 0 0 0-1.951-.003l-2.396 2.392a3.021 3.021 0 0 1-4.205.038l-.02-.019-4.276-4.193c-.652-.64-.972-1.469-.948-2.263"
    "a2.68 2.68 0 0 1 .066-.523 2.545 2.545 0 0 1 .619-1.164L9.13 8.114c1.058-1.134 3.204-1.27 4.43-.278l3.501 2.831c.593.48 1.461.387 1.94-.207a1.384 1.384 0 0 0-.207-1.943l-3.5-2.831c-.8-.647-1.766-1.045-2.774-1.202"
    "l2.015-2.158A1.384 1.384 0 0 0 13.483 0zm-2.866 12.815a1.38 1.38 0 0 0-1.38 1.382 1.38 1.38 0 0 0 1.38 1.382H20.79a1.38 1.38 0 0 0 1.38-1.382 1.38 1.38 0 0 0-1.38-1.382z")
MARKS = {  # each in a field of 24 by 24
    "portfolio": ("3D Portfolio", f'<circle cx="12" cy="12" r="6.2" fill="{SAFFRON}"/><g fill="none" stroke="{STAR}" stroke-width="1.7" stroke-linecap="round"><path d="M5.9 14.6C2.6 17 .9 19 1.5 19.9c1 1.5 7.7-1.3 13.3-5.200s9.3-8.4 8.3-9.900c-.6-.9-3.2-.3-6.7 1.3"/></g><circle cx="21.6" cy="16.5" r="1.5" fill="{TODAY}"/>'),
    "resume": ("Resume", f'<path d="M4.5 1.500h10l5 5v16h-15z" fill="none" stroke="{SAFFRON}" stroke-width="1.9" stroke-linejoin="round"/><path d="M8.3 9.500h7.400M8.3 13.500h7.400M8.3 17.500h4.6" stroke="{STAR}" stroke-width="1.8" stroke-linecap="round"/>'),
    "linkedin": ("LinkedIn", f'<rect x="1" y="1" width="22" height="22" rx="4" fill="{SAFFRON}"/><path d="M7.2 10.200v7.600M11.5 17.800v-7.600M11.5 13.600c0-4.2 5.6-4.5 5.6-.2v4.4" fill="none" stroke="{INK}" stroke-width="2.5"/><circle cx="7.2" cy="6.5" r="1.6" fill="{INK}"/>'),
    "x": ("X", f'<path d="{X}" fill="{SAFFRON}"/>'),
    "leetcode": ("LeetCode", f'<path d="{LEETCODE}" fill="{SAFFRON}"/>'),
}


def build():
    out = {}
    for seed, (name, (label, mark)) in enumerate(MARKS.items()):
        lettered = name != "x"  # the X is its own name
        w = round(16 + ICON + (10 + advance(label, SIZE, 500, .01) if lettered else 0) + 18)
        words = f'<path d="{text(label, 16 + ICON + 10, 29, SIZE, 500, .01)}" fill="{STAR}"/>' if lettered else ""
        picture = (
            f'<svg xmlns="http://www.w3.org/2000/svg" @ role="img"><title>{label}</title><defs>'
            f'<linearGradient id="b" x2="0" y2="1"><stop offset="0" stop-color="#1a2348"/><stop offset="1" stop-color="{DEEP}"/></linearGradient>'
            f'<linearGradient id="e" x2="1" y2="1"><stop offset="0" stop-color="{SAFFRON}"/><stop offset=".55" stop-color="{SAFFRON}" stop-opacity=".28"/><stop offset="1" stop-color="{SAFFRON}" stop-opacity=".75"/></linearGradient>'
            f'<clipPath id="c"><rect width="{w}" height="{HEIGHT}" rx="{HEIGHT / 2}"/></clipPath></defs>'
            f'<g clip-path="url(#c)"><rect width="{w}" height="{HEIGHT}" fill="url(#b)"/>{sky(w, HEIGHT, 40 + seed, w // 6)}</g>'
            f'<rect x=".8" y=".8" width="{w - 1.6}" height="{HEIGHT - 1.6}" rx="{HEIGHT / 2 - .8}" fill="none" stroke="url(#e)" stroke-width="1.6"/>'
            f'<g transform="translate({16 if lettered else 17} {(HEIGHT - ICON) / 2}) scale({ICON / 24:.4f})">{mark}</g>{words}</svg>')
        for end, tall, clear in (("", 40, 5), ("-phone", 31, 4)):  # the clear space is part of the picture: GitHub allows no margins
            k = tall / HEIGHT
            air = clear / k
            size = f'viewBox="{-air:.2f} {-air:.2f} {w + 2 * air:.2f} {HEIGHT + 2 * air:.2f}" width="{w * k + 2 * clear:.1f}" height="{tall + 2 * clear}"'
            out[f"button-{name}{end}.svg"] = picture.replace("@", size, 1)
    return out
