#!/usr/bin/python3
"""Draw Proccoli's app icon as SVG.

A gauge whose needle is a broccoli: the stalk is the needle's shaft and
pivot, the crown its head, so the vegetable's shape (thin stem, round
top) is the most natural part of the gauge.

The look is flat and geometric: a deep slate dial, one smooth scale (a
gradient from cool to warm: periwinkle, lavender, cream, gold; chosen
so it stays apart from the broccoli's greens with each kind of color
blindness) lit up to the reading and dim beyond it, a few dots for ticks, a smooth sparkline of
recent usage under the pivot, and a broccoli made of a handful of
overlapping circles in two greens with a soft highlight, on a pale
tapered stalk. Nothing random: the output is the same on every run.
Run ``make icons`` after changing this file; it writes the scalable SVG
and renders the PNGs.

    python3 packaging/make-logo.py [OUT.svg]
"""

from __future__ import annotations

import math
import os
import sys

SIZE = 128
CENTER = (64.0, 64.0)          # dial centre
DIAL_R = 58.0                  # the dial's edge
SCALE_R = 44.5                 # the scale's arc
SCALE_W = 7.0
SWEEP = 240.0                  # degrees, centred on 12 o'clock
PIVOT = (64.0, 74.0)           # the broccoli turns about its stalk's base
READING = 0.6                  # where the broccoli points, 0..1 along the scale
BROCCOLI_SCALE = 0.84

# The scale, start to end, cool to warm: periwinkle at rest, lavender,
# cream, then gold when the machine is busy. Chosen for color blindness:
# blue to yellow is the one hue axis protanopia, deuteranopia and
# tritanopia all keep, and every color along it stays apart from the
# broccoli's greens for each of them (simulated: delta E 21 or more), with
# no red against green and no green in the scale.
SCALE_STOPS = ((0.0, "#7d9bff"), (0.4, "#b8b4ff"), (0.75, "#ffe1a0"), (1.0, "#ffc23d"))
SPARK = "#9db0ff"              # the sparkline: the scale's calm end
# The broccoli: the crown's light, mid and dark greens, its underside, the stalk.
CROWN = ("#4fe08a", "#26a85f", "#16854a")
UNDERSIDE = "#0f6b3c"
STALK = ("#b8dc84", "#8cbf5a")
INK = "#f0f3f7"                # ticks and the pivot's cap


def f(x: float) -> str:
    return f"{x:.2f}".rstrip("0").rstrip(".")


def polar(cx: float, cy: float, r: float, deg: float) -> tuple[float, float]:
    """Point at ``deg`` degrees clockwise from 12 o'clock."""
    a = math.radians(deg)
    return cx + r * math.sin(a), cy - r * math.cos(a)


def arc_path(cx: float, cy: float, r: float, start: float, end: float) -> str:
    x0, y0 = polar(cx, cy, r, start)
    x1, y1 = polar(cx, cy, r, end)
    large = 1 if end - start > 180 else 0
    return f"M{f(x0)} {f(y0)} A{f(r)} {f(r)} 0 {large} 1 {f(x1)} {f(y1)}"


def scale_angle(t: float) -> float:
    return -SWEEP / 2 + SWEEP * t


# -- the dial ------------------------------------------------------------------------

def dial() -> list[str]:
    cx, cy = CENTER
    out = [
        # A soft shadow under a flat bottom edge, as GNOME app icons have.
        f'<circle cx="{f(cx)}" cy="{f(cy + 1.5)}" r="{f(DIAL_R)}" fill="#05070b" '
        f'fill-opacity="0.35"/>',
        f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(DIAL_R)}" fill="url(#face)"/>',
        # A hairline of light around the edge.
        f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(DIAL_R - 0.75)}" fill="none" '
        f'stroke="#ffffff" stroke-opacity="0.09" stroke-width="1.5"/>',
        # The scale's track, then the scale lit up to the reading.
        f'<path d="{arc_path(cx, cy, SCALE_R, scale_angle(0), scale_angle(1))}" fill="none" '
        f'stroke="#ffffff" stroke-opacity="0.08" stroke-width="{f(SCALE_W)}" '
        f'stroke-linecap="round"/>',
        f'<path d="{arc_path(cx, cy, SCALE_R, scale_angle(0), scale_angle(READING))}" '
        f'fill="none" stroke="url(#scale)" stroke-width="{f(SCALE_W)}" '
        f'stroke-linecap="round"/>',
    ]
    # A dot at each quarter, inside the scale.
    for i in range(5):
        x, y = polar(cx, cy, SCALE_R - SCALE_W / 2 - 5, scale_angle(i / 4))
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="1.4" fill="{INK}" '
                   f'fill-opacity="0.45"/>')
    # A smooth sparkline of recent usage under the pivot.
    out.append(f'<path d="M44 101 C49 100 51 95 56 96 S63 100 68 95 S76 89 84 88" fill="none" '
               f'stroke="{SPARK}" stroke-opacity="0.85" stroke-width="2.4" '
               'stroke-linecap="round" stroke-linejoin="round"/>')
    out.append(f'<circle cx="84" cy="88" r="2.2" fill="{SPARK}"/>')
    return out


# -- the broccoli (drawn pointing straight up from the origin) ------------------------------

CLUSTERS = [  # (x, y, r): the crown's florets, back to front
    (-17, -43, 10.5), (17, -43, 10.5), (-9, -55, 11.5), (9, -55, 11.5), (0, -45, 13),
]



def stalk() -> list[str]:
    # Tapered: narrow at the cut end, flaring into two short branches.
    body = ("M-4.5 0 C-5 -10 -6 -20 -9 -27 L-13 -33 L-7 -35 L-3 -30 L0 -36 "
            "L3 -30 L7 -35 L13 -33 L9 -27 C6 -20 5 -10 4.5 0 Z")
    return [f'<path d="{body}" fill="url(#stalk)"/>',
            # A thin highlight down its left side.
            '<path d="M-2.5 -2 C-3 -11 -3.8 -19 -6 -26" fill="none" stroke="#ffffff" '
            'stroke-opacity="0.35" stroke-width="1.2" stroke-linecap="round"/>']


def crown() -> list[str]:
    # The underside, a little lower and darker, so the crown reads round.
    out = ["".join(f'<circle cx="{x}" cy="{f(y + 2.2)}" r="{r}" fill="{UNDERSIDE}"/>'
                   for x, y, r in CLUSTERS)]
    # The florets in one gradient across the whole crown: one silhouette,
    # each floret outlined faintly where it lies over the ones behind.
    for i, (x, y, r) in enumerate(CLUSTERS):
        edge = (f' stroke="{UNDERSIDE}" stroke-opacity="0.4" stroke-width="1"'
                if i >= 2 else "")
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#floret)"{edge}/>')
    # One soft sheen across the top of the crown.
    out.append('<ellipse cx="-6" cy="-60" rx="12" ry="5" transform="rotate(-18 -6 -60)" '
               'fill="#ffffff" fill-opacity="0.14"/>')
    return out


def broccoli() -> list[str]:
    angle = scale_angle(READING)
    px, py = PIVOT
    k = f(BROCCOLI_SCALE)
    shadow = (f'<g transform="translate({f(px + 1.5)} {f(py + 2.5)}) rotate({f(angle)}) '
              f'scale({k})" fill="#000" fill-opacity="0.3">'
              + "".join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in CLUSTERS)
              + '<path d="M-4.5 0 L-9 -27 L9 -27 L4.5 0 Z"/></g>')
    inner = "\n    ".join(stalk() + crown())
    return [shadow,
            f'<g transform="translate({f(px)} {f(py)}) rotate({f(angle)}) scale({k})">'
            f'\n    {inner}\n  </g>',
            # The pivot's cap over the cut end.
            f'<circle cx="{f(px)}" cy="{f(py)}" r="5" fill="#0f131b"/>',
            f'<circle cx="{f(px)}" cy="{f(py)}" r="2.6" fill="{INK}"/>']


def defs() -> str:
    stops = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in SCALE_STOPS)
    cx, cy = CENTER
    return f"""<defs>
    <linearGradient id="face" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#232a3a"/>
      <stop offset="1" stop-color="#11151e"/>
    </linearGradient>
    <linearGradient id="scale" gradientUnits="userSpaceOnUse" x1="{f(cx - SCALE_R)}" y1="0"
        x2="{f(cx + SCALE_R)}" y2="0">{stops}</linearGradient>
    <linearGradient id="stalk" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{STALK[0]}"/>
      <stop offset="1" stop-color="{STALK[1]}"/>
    </linearGradient>
    <radialGradient id="floret" gradientUnits="userSpaceOnUse" cx="-12" cy="-64" r="44">
      <stop offset="0" stop-color="{CROWN[0]}"/>
      <stop offset="0.55" stop-color="{CROWN[1]}"/>
      <stop offset="1" stop-color="{CROWN[2]}"/>
    </radialGradient>
  </defs>"""


def svg() -> str:
    body = "\n  ".join(dial() + broccoli())
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE}" height="{SIZE}" '
            f'viewBox="0 0 {SIZE} {SIZE}">\n  <title>Proccoli</title>\n  {defs()}\n  {body}\n'
            f'</svg>\n')


def main() -> int:
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    sys.path.insert(0, os.path.join(root, "src"))
    from proccoli import APP_ID
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        root, "data", "icons", "hicolor", "scalable", "apps", f"{APP_ID}.svg")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(svg())
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
