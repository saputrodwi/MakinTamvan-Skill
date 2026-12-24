#!/usr/bin/env python3
"""Accessibility spot-checks for Android Compose/XML (Python 3 stdlib only).

Usage:
  accessibility_audit.py          changed files (or --all)
  accessibility_audit.py PATH...
  accessibility_audit.py --json

Best-effort heuristics. Every finding is 'requires verification' unless the
missing contentDescription is unambiguous. See references/visual-review.md.
"""
import json
import os
import re
import sys

SKIP_DIRS = {".git", "build", ".gradle", ".idea", "node_modules", ".opencode", ".claude", "out", "generated", ".cxx"}
EXTS = (".kt", ".xml")
MAX_BYTES = 1000000

RULES = {
    "missing-content-desc": ("HIGH", "Icon/Image call without contentDescription",
                             "Add contentDescription = stringResource(...) or null when decorative"),
    "small-touch": ("MEDIUM", "Clickable element with explicit size under 48dp",
                    "Use minimumInteractiveComponentSize() or sizeIn(minWidth = 48.dp, minHeight = 48.dp)"),
    "fixed-height-text": ("MEDIUM", "Fixed height on a Button/Text container",
                          "Use heightIn(min = 48.dp) instead of height(...) so 1.3x font scale does not clip"),
    "xml-image-no-contentdesc": ("HIGH", "ImageView without android:contentDescription",
                                 "Add android:contentDescription or tools:ignore=\"MissingContentDescription\" if decorative"),
    "xml-click-small": ("MEDIUM", "XML clickable view with small layout_width/height",
                        "Ensure at least 48dp touch target (minWidth/minHeight)"),
}


def run_git(args, cwd):
    try:
        import subprocess
        p = subprocess.run(["git"] + args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           universal_newlines=True, timeout=20)
        return p.stdout if p.returncode == 0 else None
    except Exception:
        return None


def git_root(cwd):
    out = run_git(["rev-parse", "--show-toplevel"], cwd)
    return out.strip() if out else None


def skipped(rel):
    return any(part in SKIP_DIRS for part in rel.replace("\\", "/").split("/")[:-1])


def files_to_scan(root, argv):
    scan_all = "--all" in argv
    paths = [a for a in argv if not a.startswith("--")]
    in_git = git_root(root) is not None
    if paths:
        out = []
        for p in paths:
            ap = os.path.abspath(p)
            if os.path.isfile(ap):
                out.append(os.path.relpath(ap, root))
            elif os.path.isdir(ap):
                for dp, dn, fn in os.walk(ap):
                    dn[:] = [d for d in dn if d not in SKIP_DIRS]
                    out += [os.path.relpath(os.path.join(dp, f), root) for f in fn if f.endswith(EXTS)]
        return sorted(set(out))
    if scan_all or not in_git:
        out = []
        for dp, dn, fn in os.walk(root):
            dn[:] = [d for d in dn if d not in SKIP_DIRS]
            out += [os.path.relpath(os.path.join(dp, f), root) for f in fn if f.endswith(EXTS)]
        return sorted(out)
    names = set()
    for args in (["diff", "--name-only", "HEAD"], ["diff", "--name-only"],
                 ["diff", "--name-only", "--cached"], ["ls-files", "--others", "--exclude-standard"]):
        out = run_git(args, root)
        if out:
            names.update(x for x in out.splitlines() if x)
    return sorted(n for n in names if n.endswith(EXTS) and not skipped(n))


def match_close(code, start):
    op = code[start]
    cl = ")" if op == "(" else "}"
    depth = 0
    for k in range(start, len(code)):
        if code[k] == op:
            depth += 1
        elif code[k] == cl:
            depth -= 1
            if depth == 0:
                return k
    return -1


def second_arg_positional(args):
    depth, parts, cur = 0, [], []
    for ch in args:
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    parts.append("".join(cur))
    if len(parts) < 2 or not parts[1].strip():
        return False
    second, d = parts[1], 0
    for k, ch in enumerate(second):
        if ch in "([{":
            d += 1
        elif ch in ")]}":
            d -= 1
        elif ch == "=" and d == 0 and second[k + 1:k + 2] != "=" and second[k - 1:k] not in "!<>=":
            return False
    return True


def scan_file(rel, text):
    hits = []
    lines = text.split("\n")

    def add(rule, off):
        sev, desc, fix = RULES[rule]
        hits.append({"file": rel, "line": text.count("\n", 0, off) + 1, "rule": rule,
                     "severity": sev, "status": "requires verification",
                     "message": desc, "fix": fix})

    if rel.endswith(".kt"):
        for m in re.finditer(r"\b(Icon|Image)\(", text):
            pre = text[max(0, m.start() - 4):m.start()]
            if pre.endswith("fun "):
                continue
            end = match_close(text, m.end() - 1)
            if end == -1:
                continue
            args = text[m.end():end]
            if "contentDescription" not in args and not second_arg_positional(args):
                add("missing-content-desc", m.start())
        for i, ln in enumerate(lines):
            if re.search(r"clickable|toggleable|selectable|IconButton\(", ln):
                win = "\n".join(lines[max(0, i - 2):i + 3])
                if re.search(r"minimumInteractiveComponentSize|sizeIn\(|heightIn\(|widthIn\(|defaultMinSize", win):
                    continue
                for sm in re.finditer(r"\.(?:size|height|width|requiredSize|requiredHeight|requiredWidth)\(\s*(\d+(?:\.\d+)?)\.dp", win):
                    if float(sm.group(1)) < 48:
                        add("small-touch", sum(len(x) + 1 for x in lines[:i]))
                        break
    if rel.endswith(".kt"):
        for m in re.finditer(r"\.height\(\s*(\d+(?:\.\d+)?)\.dp\s*\)", text):
            if float(m.group(1)) < 48:
                add("fixed-height-text", m.start())
    elif rel.endswith(".xml"):
        for m in re.finditer(r"<ImageView\b[^>]*>", text, re.S):
            tag = m.group(0)
            if "android:contentDescription" not in tag and "tools:ignore" not in tag:
                add("xml-image-no-contentdesc", m.start())
        for m in re.finditer(r"<(?:ImageButton|Button|TextView)\b[^>]*android:onClick=\"[^\"]+\"[^>]*>", text, re.S):
            tag = m.group(0)
            for d in re.finditer(r"android:(layout_width|layout_height|minWidth|minHeight)=\"(\d+(?:\.\d+)?)dp\"", tag):
                if float(d.group(2)) < 48:
                    add("xml-click-small", m.start())
                    break
    seen = set()
    uniq = []
    for h in hits:
        key = (h["rule"], h["file"], h["line"])
        if key not in seen:
            seen.add(key)
            uniq.append(h)
    return uniq


def main(argv):
    as_json = "--json" in argv
    root = git_root(os.getcwd()) or os.getcwd()
    files = files_to_scan(root, argv)
    findings = []
    for rel in files:
        try:
            if os.path.getsize(os.path.join(root, rel)) > MAX_BYTES:
                continue
            with open(os.path.join(root, rel), "r", encoding="utf-8", errors="replace") as fh:
                findings.extend(scan_file(rel, fh.read()))
        except OSError:
            continue
    order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3, "INFO": 4}
    findings.sort(key=lambda x: (order[x["severity"]], x["file"], x["line"]))
    if as_json:
        print(json.dumps({"files": len(files), "findings": findings}, indent=1))
        return 0
    print("accessibility audit: %d files, %d findings (best-effort heuristics, requires verification)" %
          (len(files), len(findings)))
    for f in findings:
        print("  %s:%d  [%s] %s -> %s" % (f["file"], f["line"], f["severity"], f["message"], f["fix"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
