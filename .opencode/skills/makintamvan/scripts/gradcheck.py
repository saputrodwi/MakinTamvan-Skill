#!/usr/bin/env python3
"""Gradient stop checker (Python 3 stdlib only).

Usage:
  gradcheck.py STOP_A STOP_B [STOP_C]

Validates gradient stops computed per references/color-theory.md
"Gradient recipe":
  - adjacent stops: hue shift <= 30 deg (analogous only), saturation shift
    <= 20 points, lightness step 10-40 points
  - no pure #000000 or #FFFFFF stops
  - WCAG text contrast reported for the lightest and darkest stop
Exit 1 if any hard check fails.
"""
import colorsys
import sys

HUE_MAX, SAT_MAX = 30.0, 20.0
L_MIN, L_MAX = 10.0, 40.0


def parse(text):
    s = text.strip().lower().lstrip("#")
    if len(s) == 8:
        s = s[2:]
    if len(s) == 3:
        s = "".join(ch * 2 for ch in s)
    if len(s) != 6:
        raise ValueError("bad color: %r" % text)
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def hsl(rgb):
    h, l, s = colorsys.rgb_to_hls(rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0)
    return h * 360.0, s * 100.0, l * 100.0


def _lin(v):
    v = v / 255.0
    return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4


def luminance(rgb):
    return 0.2126 * _lin(rgb[0]) + 0.7152 * _lin(rgb[1]) + 0.0722 * _lin(rgb[2])


def contrast(fg, bg):
    l1, l2 = luminance(fg), luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def main(argv):
    args = argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if not 2 <= len(args) <= 3:
        print("error: give 2 or 3 stop colors")
        return 2
    try:
        stops = [parse(a) for a in args]
    except ValueError as exc:
        print("error: %s" % exc)
        return 2

    ok = True
    for i, rgb in enumerate(stops):
        h, s, l = hsl(rgb)
        print("stop %d #%02X%02X%02X  hsl %.0f %.0f%% %.0f%%" % (i + 1, rgb[0], rgb[1], rgb[2], h, s, l))
        if rgb in ((0, 0, 0), (255, 255, 255)):
            print("  FAIL: pure black/white stop; use an off-tone instead")
            ok = False

    for i in range(len(stops) - 1):
        h1, s1, l1 = hsl(stops[i])
        h2, s2, l2 = hsl(stops[i + 1])
        dh = abs(h1 - h2)
        dh = min(dh, 360.0 - dh)
        ds = abs(s1 - s2)
        dl = abs(l1 - l2)
        print("delta %d->%d: hue %.0f (max %.0f) sat %.0f (max %.0f) light %.0f (%.0f-%.0f)"
              % (i + 1, i + 2, dh, HUE_MAX, ds, SAT_MAX, dl, L_MIN, L_MAX))
        if dh > HUE_MAX:
            print("  FAIL: hue shift too large; same hue family only")
            ok = False
        if ds > SAT_MAX:
            print("  WARN: saturation jump; move toward neutral for depth")
        if dl < L_MIN:
            print("  WARN: lightness step too small; gradient will be invisible")
        elif dl > L_MAX:
            print("  FAIL: lightness step too large; it will band")
            ok = False

    lightest = max(stops, key=luminance)
    darkest = min(stops, key=luminance)
    print("text on gradient:")
    print("  lightest stop #%02X%02X%02X: white %.2f:1  black %.2f:1"
          % (lightest[0], lightest[1], lightest[2], contrast((255, 255, 255), lightest),
             contrast((0, 0, 0), lightest)))
    print("  darkest stop  #%02X%02X%02X: white %.2f:1  black %.2f:1"
          % (darkest[0], darkest[1], darkest[2], contrast((255, 255, 255), darkest),
             contrast((0, 0, 0), darkest)))
    print("  rule: text must clear 4.5:1 on the WORST stop, else add a solid scrim or keep text away")

    print("verdict: %s" % ("OK" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
