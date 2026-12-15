#!/usr/bin/env python3
"""WCAG contrast checker (Python 3 stdlib only).

Usage:
  contrast.py <fg> <bg>                 one pair
  contrast.py --scheme FILE             many pairs (FILE or - for stdin)
  contrast.py --strict ...              exit 1 if any pair fails its requirement

Color formats: #RRGGBB, RRGGBB, #RGB, 0xFFRRGGBB or #AARRGGBB (alpha is ignored).

Scheme file, one pair per line ('#' at line start or after two spaces = comment):
  onPrimary=#FFFFFF/#0B6E4F
  onSurface #1A1C1A #F6FBF6
  outline=#707972/#F6FBF6      (names with 'outline' or 'icon' need 3:1, others 4.5:1)
"""
import re
import sys

NORMAL, LARGE, ICON = 4.5, 3.0, 3.0


def parse_color(text):
    s = text.strip().lower()
    if s.startswith("0x"):
        s = s[2:]
    s = s.lstrip("#")
    if re.fullmatch(r"[0-9a-f]{3}", s):
        s = "".join(ch * 2 for ch in s)
    elif re.fullmatch(r"[0-9a-f]{8}", s):
        s = s[2:]
    if not re.fullmatch(r"[0-9a-f]{6}", s):
        raise ValueError("bad color: %r" % text)
    return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)


def _lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def luminance(rgb):
    r, g, b = rgb
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def ratio(fg, bg):
    l1, l2 = luminance(fg), luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def verdict(ok):
    return "pass" if ok else "FAIL"


def report_pair(fg_text, bg_text):
    r = ratio(parse_color(fg_text), parse_color(bg_text))
    print("ratio %.2f:1" % r)
    print("  normal text (4.5) : %s" % verdict(r >= NORMAL))
    print("  large text  (3.0) : %s" % verdict(r >= LARGE))
    print("  icons/UI    (3.0) : %s" % verdict(r >= ICON))
    print("  AAA normal  (7.0) : %s" % verdict(r >= 7.0))
    return r >= NORMAL


def parse_scheme_line(line):
    line = line.strip()
    if not line or line.startswith("#") and "/" not in line and " " not in line:
        return None
    line = re.split(r"\s{2,}#", line)[0]
    name = ""
    if "=" in line:
        name, line = line.split("=", 1)
        name = name.strip()
    parts = [p for p in re.split(r"[\s/]+", line.strip()) if p]
    if len(parts) != 2:
        raise ValueError("need two colors: %r" % line)
    return name or "pair", parts[0], parts[1]


def run_scheme(path):
    stream = sys.stdin if path == "-" else open(path, "r", encoding="utf-8", errors="replace")
    failed = 0
    total = 0
    try:
        for n, raw in enumerate(stream, 1):
            try:
                item = parse_scheme_line(raw)
            except ValueError as exc:
                print("line %d: %s" % (n, exc))
                failed += 1
                continue
            if item is None:
                continue
            name, fg, bg = item
            try:
                r = ratio(parse_color(fg), parse_color(bg))
            except ValueError as exc:
                print("line %d: %s" % (n, exc))
                failed += 1
                continue
            need = ICON if re.search(r"outline|icon", name, re.I) else NORMAL
            ok = r >= need
            total += 1
            if not ok:
                failed += 1
            print("%-24s %6.2f:1  need %.1f  %s" % (name, r, need, verdict(ok)))
    finally:
        if stream is not sys.stdin:
            stream.close()
    print("-- %d pairs, %d failing" % (total, failed))
    return failed == 0


def main(argv):
    args = [a for a in argv if a != "--strict"]
    strict = "--strict" in argv
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    try:
        if args[0] == "--scheme":
            if len(args) < 2:
                print("error: --scheme needs a file (or -)")
                return 2
            ok = run_scheme(args[1])
        elif len(args) == 2:
            ok = report_pair(args[0], args[1])
        else:
            print("error: give exactly two colors, or --scheme FILE")
            return 2
    except (ValueError, OSError) as exc:
        print("error: %s" % exc)
        return 2
    return 0 if (ok or not strict) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
