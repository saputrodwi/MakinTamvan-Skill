#!/usr/bin/env python3
"""MakinTamvan static UI audit for Android Kotlin / Compose projects.

Python 3.8+, standard library only. Never runs a build.

Usage:
  audit.py                 audit files changed in git (staged, unstaged, untracked)
  audit.py --all           audit the whole project
  audit.py PATH [PATH...]  audit given files or directories
  audit.py --json          machine-readable output
  audit.py --max N         max findings printed per rule (default 25, 0 = unlimited)
  audit.py --help

Outside a git repo it falls back to scanning the project. Exit code 1 only if
there are errors (warnings never fail).
"""
import bisect
import json
import os
import re
import subprocess
import sys

# ---------------------------------------------------------------------------
# RULE TABLE: id -> (severity, message). Extend here, then add a check below.
# ---------------------------------------------------------------------------
RULES = {
    "hardcoded-color":   ("error",   "Hardcoded color outside theme files; use MaterialTheme.colorScheme or a token"),
    "magic-size":        ("warning", "Magic dp/sp number outside token files; use Spacing/Shapes/Typography tokens"),
    "hardcoded-string":  ("warning", "Hardcoded user-facing string; use stringResource(R.string.x)"),
    "emoji":             ("error",   "Emoji or pictograph character; use a real icon or plain text"),
    "icon-no-desc":      ("error",   "Icon/Image without contentDescription (use null if decorative)"),
    "small-touch":       ("warning", "Clickable element with explicit size under 48dp (best-effort)"),
    "lazy-no-key":       ("warning", "Lazy list items() without key = (best-effort)"),
    "bang-bang":         ("error",   "Non-null assertion (!!) in UI code"),
    "global-scope":      ("error",   "GlobalScope in UI code; use a lifecycle-bound scope"),
    "blocking-call":     ("error",   "runBlocking/Thread.sleep in UI code"),
    "leftover":          ("warning", "TODO/FIXME/Lorem leftover"),
    "lazy-in-scroll":    ("warning", "Lazy list inside verticalScroll (infinite height crash) (best-effort)"),
    "cleartext":         ("error",   "usesCleartextTraffic=true in manifest"),
    "exported-true":     ("warning", "exported=\"true\" component in manifest; confirm it is intended"),
    "new-permission":    ("warning", "uses-permission in manifest; confirm it is intended"),
    "webview-js":        ("warning", "WebView JavaScript enabled; confirm it is needed"),
    "log-sensitive":     ("warning", "Log call mentions sensitive data (password/token/secret)"),
    "gradient-tint":     ("error",   "Gradient brush passed as icon tint; tint icons with one color from colorScheme"),
    "gradient-many-stops": ("warning", "Gradient brush with more than 3 color stops; keep it to 2-3 (color-theory.md)"),
    "gradient-brush":    ("warning", "Gradient brush in use: confirm it is the single hero surface and verify stops with gradcheck.py"),
    "mixed-stroke-width": ("warning", "Custom icon file mixes stroke widths; one set = one weight (iconography.md)"),
    "abs-position":      ("warning", "Absolute offset for placement; menus and text should use flow layout + spacing tokens (best-effort)"),
}

# Paths (forward slashes, lowercase) where raw colors / magic sizes are legitimate.
THEME_PATH = re.compile(r"(/ui/theme/|/theme/|/color\.kt$|/colors\.kt$|/theme\.kt$|/type\.kt$|/shape\.kt$|"
                        r"/spacing\.kt$|/dimens?\.kt$|/tokens?\.kt$|/palette)")
SKIP_DIRS = {".git", "build", ".gradle", ".idea", "node_modules", ".opencode", ".claude", "out", "generated", ".cxx"}
EXTS = (".kt", ".xml")
MAX_BYTES = 1000000

EMOJI_RE = re.compile(
    r"[\U0001F000-\U0001FAFF\u2190-\u21FF\u2300-\u23FF\u25A0-\u25FF\u2600-\u27BF"
    r"\u2900-\u297F\u2B00-\u2BFF\uFE0F\u200D]")
COLOR_KT = re.compile(r"\bColor\(\s*0[xX][0-9A-Fa-f]{6,8}|Color\.parseColor\(|#[0-9A-Fa-f]{6,8}\b")
COLOR_XML = re.compile(r"#[0-9A-Fa-f]{6,8}\b")
SIZE_RE = re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)\.(dp|sp)\b")
STRING_RE = re.compile(
    r"(?:\bText\(\s*|\b(?:text|title|label|placeholder|contentDescription|subtitle|supportingText)\s*=\s*)"
    r"\"((?:[^\"\\$]|\\.)*)\"")
LEFTOVER_RE = re.compile(r"\b(TODO|FIXME)\b|Lorem")
SIZE_MOD = re.compile(r"\.(?:size|height|width|requiredSize|requiredHeight|requiredWidth)\(\s*(\d+(?:\.\d+)?)\.dp")
TOUCH_HINT = re.compile(r"clickable|toggleable|selectable|IconButton\(")
TOUCH_OK = re.compile(r"minimumInteractiveComponentSize|sizeIn\(|heightIn\(|widthIn\(|defaultMinSize")
LOG_RE = re.compile(r"\bLog\.[dviwe]\(.*(password|passwd|token|secret|apikey)", re.I)
GRAD_CALL = re.compile(r"\b(linearGradient|radialGradient|sweepGradient|verticalGradient|horizontalGradient)\(")
GRAD_ANY = re.compile(r"\b(?:linearGradient|verticalGradient|horizontalGradient|radialGradient|sweepGradient)\(")
ABS_OFFSET = re.compile(r"\.offset\(\s*[^)]*?\.dp")
STROKE_W = re.compile(r"\bstrokeWidth\s*=\s*([0-9]+(?:\.[0-9]+)?)")


# ---------------------------------------------------------------------------
# Kotlin preprocessing
# ---------------------------------------------------------------------------
def strip_kotlin(text):
    """Return (nocomment, code). Same length/newlines as text.
    nocomment: comments blanked. code: comments AND string contents blanked."""
    n = len(text)
    nc = list(text)
    cd = list(text)
    i = 0
    depth = 0
    while i < n:
        c = text[i]
        two = text[i:i + 2]
        if depth:
            if two == "/*":
                depth += 1
                nc[i] = nc[i + 1] = cd[i] = cd[i + 1] = " "
                i += 2
            elif two == "*/":
                depth -= 1
                nc[i] = nc[i + 1] = cd[i] = cd[i + 1] = " "
                i += 2
            else:
                if c != "\n":
                    nc[i] = cd[i] = " "
                i += 1
        elif two == "/*":
            depth = 1
            nc[i] = nc[i + 1] = cd[i] = cd[i + 1] = " "
            i += 2
        elif two == "//":
            while i < n and text[i] != "\n":
                nc[i] = cd[i] = " "
                i += 1
        elif text.startswith('"""', i):
            i += 3
            while i < n and not text.startswith('"""', i):
                if text[i] != "\n":
                    cd[i] = " "
                i += 1
            i += 3
        elif c == '"':
            i += 1
            while i < n and text[i] != '"' and text[i] != "\n":
                if text[i] == "\\" and i + 1 < n:
                    cd[i] = " "
                    i += 1
                cd[i] = " "
                i += 1
            i += 1
        elif c == "'":
            j = i + 1
            if j < n and text[j] == "\\":
                j += 2
            else:
                j += 1
            k = text.find("'", j, j + 8)
            i = (k + 1) if k != -1 else i + 1
        else:
            i += 1
    return "".join(nc), "".join(cd)


def match_close(code, start):
    """start is index of '(' or '{'. Return index of its matching close or -1."""
    op = code[start]
    cl = ")" if op == "(" else "}"
    depth = 0
    for k in range(start, len(code)):
        ch = code[k]
        if ch == op:
            depth += 1
        elif ch == cl:
            depth -= 1
            if depth == 0:
                return k
    return -1


def second_arg_positional(args):
    """True if the call has a 2nd top-level argument without 'name =' (positional contentDescription)."""
    depth = 0
    parts = []
    cur = []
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
    second = parts[1]
    d = 0
    for k, ch in enumerate(second):
        if ch in "([{":
            d += 1
        elif ch in ")]}":
            d -= 1
        elif ch == "=" and d == 0 and second[k + 1:k + 2] != "=" and second[k - 1:k] not in "!<>=":
            return False
    return True


class Ctx(object):
    def __init__(self, rel, text, is_kt):
        self.rel = rel
        self.text = text
        self.is_kt = is_kt
        self.findings = []
        self.starts = [0]
        for m in re.finditer("\n", text):
            self.starts.append(m.end())
        if is_kt:
            self.nocomment, self.code = strip_kotlin(text)
        else:
            self.nocomment = self.code = text
        self.is_ui = is_kt and ("@Composable" in text or "Activity" in text)
        self.preview_ranges = self._preview_ranges() if is_kt else []

    def line_of(self, off):
        return bisect.bisect_right(self.starts, off)

    def add(self, rule, off):
        sev, msg = RULES[rule]
        self.findings.append({"file": self.rel, "line": self.line_of(off), "rule": rule,
                              "severity": sev, "message": msg})

    def _preview_ranges(self):
        out = []
        for m in re.finditer(r"@Preview", self.code):
            f = self.code.find("fun ", m.end())
            if f == -1:
                continue
            b = self.code.find("{", f)
            e = self.code.find("=", f)
            if b == -1:
                continue
            if e != -1 and e < b and "(" not in self.code[e:b][:2]:
                # expression body: cover to the end of the next statement line
                out.append((m.start(), self.code.find("\n", e) + 1 or len(self.code)))
                continue
            end = match_close(self.code, b)
            if end != -1:
                out.append((m.start(), end))
        return out

    def in_preview(self, off):
        for a, b in self.preview_ranges:
            if a <= off <= b:
                return True
        return False


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------
def check_common(ctx):
    for m in EMOJI_RE.finditer(ctx.text):
        ctx.add("emoji", m.start())
    for m in LEFTOVER_RE.finditer(ctx.text):
        ctx.add("leftover", m.start())


def check_kotlin(ctx):
    code, nc = ctx.code, ctx.nocomment
    low = ("/" + ctx.rel.replace("\\", "/")).lower()
    is_theme = bool(THEME_PATH.search(low))
    is_test = "/test/" in low or "/androidtest/" in low

    if not is_theme and not is_test:
        for m in COLOR_KT.finditer(nc):
            if not ctx.in_preview(m.start()):
                ctx.add("hardcoded-color", m.start())
        for m in SIZE_RE.finditer(code):
            val = float(m.group(1))
            if val in (0.0, 1.0) or ctx.in_preview(m.start()):
                continue
            ctx.add("magic-size", m.start())

    if not is_test and "@Composable" in code:
        for m in STRING_RE.finditer(nc):
            if re.search(r"[A-Za-z]", m.group(1)) and not ctx.in_preview(m.start()):
                ctx.add("hardcoded-string", m.start())

    for m in re.finditer(r"\b(Icon|Image)\(", code):
        pre = code[max(0, m.start() - 4):m.start()]
        if pre.endswith("fun "):
            continue
        end = match_close(code, m.end() - 1)
        if end == -1:
            continue
        args = code[m.end():end]
        if "contentDescription" in args or second_arg_positional(args):
            continue
        ctx.add("icon-no-desc", m.start())

    if "Lazy" in code:
        for m in re.finditer(r"(?<![\w.])(items|itemsIndexed)\(", code):
            end = match_close(code, m.end() - 1)
            if end != -1 and not re.search(r"\bkey\s*=", code[m.end():end]):
                ctx.add("lazy-no-key", m.start())

    if ctx.is_ui and not is_test:
        for m in re.finditer(r"!!", code):
            ctx.add("bang-bang", m.start())
        for m in re.finditer(r"\bGlobalScope\b", code):
            ctx.add("global-scope", m.start())
        for m in re.finditer(r"\brunBlocking\b|\bThread\.sleep\b", code):
            ctx.add("blocking-call", m.start())

    seen = set()
    lines = code.split("\n")
    for i, ln in enumerate(lines):
        if TOUCH_HINT.search(ln):
            win = "\n".join(lines[max(0, i - 2):i + 3])
            if TOUCH_OK.search(win):
                continue
            for sm in SIZE_MOD.finditer(win):
                if float(sm.group(1)) < 48 and i not in seen:
                    seen.add(i)
                    ctx.add("small-touch", ctx.starts[i])

    for m in re.finditer(r"\bverticalScroll\(", code):
        close = match_close(code, m.end() - 1)
        if close == -1:
            continue
        depth = 0
        k = close + 1
        encl = -1
        while k < len(code):
            ch = code[k]
            if ch == "(":
                depth += 1
            elif ch == ")":
                if depth == 0:
                    encl = k
                    break
                depth -= 1
            elif ch == "\n" and k - close > 600:
                break
            k += 1
        if encl == -1:
            continue
        b = code.find("{", encl)
        if b == -1 or code[encl + 1:b].strip():
            continue
        e = match_close(code, b)
        if e != -1 and re.search(r"\bLazy(Column|VerticalGrid|VerticalStaggeredGrid)\b", code[b:e]):
            ctx.add("lazy-in-scroll", m.start())

    for m in re.finditer(r"javaScriptEnabled\s*=\s*true", code):
        ctx.add("webview-js", m.start())
    for m in LOG_RE.finditer(nc):
        ctx.add("log-sensitive", m.start())

    if "Brush" in code and not is_test:
        for m in GRAD_CALL.finditer(code):
            end = match_close(code, m.end() - 1)
            if end == -1:
                continue
            if len(re.findall(r"\bColor\s*\(", code[m.start():end])) > 3:
                ctx.add("gradient-many-stops", m.start())
        for m in re.finditer(r"\btint\s*=\s*Brush\.", code):
            ctx.add("gradient-tint", m.start())
    if not is_test and ("ImageVector" in code or "@Composable" in code):
        widths = []
        mix_at = None
        for m in STROKE_W.finditer(code):
            v = m.group(1)
            if v not in widths:
                if len(widths) == 1 and mix_at is None:
                    mix_at = m.start()
                widths.append(v)
        if len(widths) > 1:
            ctx.add("mixed-stroke-width", mix_at)
    if "Brush" in code and not is_test:
        for m in GRAD_ANY.finditer(code):
            ctx.add("gradient-brush", m.start())
    if "@Composable" in code and not is_test:
        for m in ABS_OFFSET.finditer(code):
            if not ctx.in_preview(m.start()):
                ctx.add("abs-position", m.start())


def check_xml(ctx):
    base = os.path.basename(ctx.rel)
    low = "/" + ctx.rel.replace("\\", "/").lower()
    if base == "AndroidManifest.xml":
        for m in re.finditer(r"usesCleartextTraffic\s*=\s*\"true\"", ctx.text):
            ctx.add("cleartext", m.start())
        for m in re.finditer(r"exported\s*=\s*\"true\"", ctx.text):
            ctx.add("exported-true", m.start())
        for m in re.finditer(r"<uses-permission", ctx.text):
            ctx.add("new-permission", m.start())
        return
    skip_color = ("/values" in low or "/drawable" in low or "/mipmap" in low or "/color/" in low
                  or "/test/" in low)
    if not skip_color:
        for m in COLOR_XML.finditer(ctx.text):
            ctx.add("hardcoded-color", m.start())


# ---------------------------------------------------------------------------
# File discovery
# ---------------------------------------------------------------------------
def run_git(args, cwd):
    try:
        p = subprocess.run(["git"] + args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           universal_newlines=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    return p.stdout if p.returncode == 0 else None


def git_root(cwd):
    out = run_git(["rev-parse", "--show-toplevel"], cwd)
    return out.strip() if out else None


def changed_files(root):
    names = set()
    for args in (["diff", "--name-only", "HEAD"], ["diff", "--name-only"], ["diff", "--name-only", "--cached"],
                 ["ls-files", "--others", "--exclude-standard"]):
        out = run_git(args, root)
        if out:
            names.update(x for x in out.splitlines() if x)
    return sorted(n for n in names if n.endswith(EXTS) and not skipped(n))


def skipped(rel):
    return any(part in SKIP_DIRS for part in rel.replace("\\", "/").split("/")[:-1])


def walk(base, root):
    out = []
    if os.path.isfile(base):
        return [os.path.relpath(base, root)] if base.endswith(EXTS) else []
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for f in filenames:
            if f.endswith(EXTS):
                out.append(os.path.relpath(os.path.join(dirpath, f), root))
    return sorted(out)


def audit_file(root, rel):
    path = os.path.join(root, rel)
    try:
        if os.path.getsize(path) > MAX_BYTES:
            return []
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError:
        return []
    is_kt = rel.endswith(".kt")
    ctx = Ctx(rel.replace("\\", "/"), text, is_kt)
    try:
        check_common(ctx)
        if is_kt:
            check_kotlin(ctx)
        else:
            check_xml(ctx)
    except Exception as exc:  # never crash on odd input
        ctx.findings.append({"file": ctx.rel, "line": 0, "rule": "internal", "severity": "warning",
                             "message": "audit skipped part of file: %s" % exc})
    return ctx.findings


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main(argv):
    if "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0
    as_json = "--json" in argv
    scan_all = "--all" in argv
    limit = 25
    paths = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--max" and i + 1 < len(argv):
            try:
                limit = int(argv[i + 1])
            except ValueError:
                print("error: --max needs a number")
                return 2
            i += 1
        elif not a.startswith("--"):
            paths.append(a)
        i += 1

    cwd = os.getcwd()
    root = git_root(cwd) or cwd
    in_git = git_root(cwd) is not None

    if paths:
        files = []
        for p in paths:
            files.extend(walk(os.path.abspath(p), root))
        mode = "paths"
    elif scan_all or not in_git:
        files = walk(root, root)
        mode = "all" if scan_all else "all (not a git repo)"
    else:
        files = changed_files(root)
        mode = "changed files"

    findings = []
    for rel in files:
        findings.extend(audit_file(root, rel))
    errors = [f for f in findings if f["severity"] == "error"]
    warnings = [f for f in findings if f["severity"] == "warning"]

    if as_json:
        print(json.dumps({"mode": mode, "files": len(files), "errors": errors, "warnings": warnings,
                          "summary": {"errors": len(errors), "warnings": len(warnings)}}, indent=1))
        return 1 if errors else 0

    print("audit mode: %s, files: %d" % (mode, len(files)))
    for title, group in (("ERRORS", errors), ("WARNINGS", warnings)):
        if not group:
            continue
        print("\n%s" % title)
        counts = {}
        hidden = {}
        for f in sorted(group, key=lambda x: (x["rule"], x["file"], x["line"])):
            counts[f["rule"]] = counts.get(f["rule"], 0) + 1
            if limit and counts[f["rule"]] > limit:
                hidden[f["rule"]] = hidden.get(f["rule"], 0) + 1
                continue
            print("%s:%d  [%s] %s" % (f["file"], f["line"], f["rule"], f["message"]))
        for rule, n in hidden.items():
            print("  ... %d more [%s] (use --max 0 to show all)" % (n, rule))
    print("\nsummary: %d errors, %d warnings in %d files" % (len(errors), len(warnings), len(files)))
    return 1 if errors else 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:
        sys.exit(130)
