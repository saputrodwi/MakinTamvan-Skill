#!/usr/bin/env python3
"""Android resource / manifest static spot-checks (Python 3 stdlib only).

Usage:
  resource_audit.py [PROJECT_ROOT]     default: current directory
  resource_audit.py --json

Checks well-formedness, duplicate names, R references, and basic manifest
consistency. No builds, no aapt, no Android SDK required.
"""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

SKIP_DIRS = {".git", "build", ".gradle", ".idea", "node_modules", ".opencode", ".claude", "out", "generated", ".cxx"}
AOSP_NS = "{http://schemas.android.com/apk/res/android}"


def add(findings, severity, rule, rel, line, msg, fix, status="confirmed"):
    findings.append({"file": rel, "line": line, "rule": rule, "severity": severity,
                     "status": status, "message": msg, "fix": fix})


def main(argv):
    as_json = "--json" in argv
    root = next((a for a in argv if not a.startswith("--")), os.getcwd())
    findings = []
    res_dir = None
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        if os.path.basename(dirpath) == "res" and "values" in os.listdir(dirpath):
            res_dir = dirpath
            break
    if res_dir is None:
        print("resource audit: no res/values directory found; nothing to check")
        return 0

    # 1. XML well-formedness + duplicate resource names in values/
    seen = {}
    for dirpath, dirnames, filenames in os.walk(res_dir):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if not fn.endswith(".xml"):
                continue
            path = os.path.join(dirpath, fn)
            rel = os.path.relpath(path, root)
            try:
                tree = ET.parse(path)
            except ET.ParseError as exc:
                add(findings, "CRITICAL", "xml-malformed", rel, getattr(exc, "position", (1, 1))[0],
                    "Malformed XML: %s" % exc, "Fix the XML syntax; CI resource validation will fail otherwise")
                continue
            r = tree.getroot()
            if os.path.basename(dirpath).startswith("values"):
                for child in r:
                    name = child.get("name")
                    if not name:
                        continue
                    key = (child.tag, name)
                    if key in seen:
                        add(findings, "CRITICAL", "duplicate-resource", rel, 1,
                            "Duplicate %s name '%s' (already in %s)" % (child.tag, name, seen[key]),
                            "Rename or remove one of the definitions")
                    else:
                        seen[key] = rel
                    if child.tag == "string" and re.search(r"[\U0001F000-\U0001FAFF]", "".join(child.itertext())):
                        add(findings, "HIGH", "emoji-in-string", rel, 1,
                            "Emoji in string resource '%s'" % name,
                            "Replace with a real icon or plain text")

    # 2. Manifest checks
    manifest = os.path.join(root, "app", "src", "main", "AndroidManifest.xml")
    if not os.path.isfile(manifest):
        for dp, dn, fn in os.walk(root):
            dn[:] = [d for d in dn if d not in SKIP_DIRS]
            if "AndroidManifest.xml" in fn and "src" in dp.lower():
                manifest = os.path.join(dp, "AndroidManifest.xml")
                break
    if os.path.isfile(manifest):
        rel = os.path.relpath(manifest, root)
        try:
            mroot = ET.parse(manifest).getroot()
        except ET.ParseError as exc:
            add(findings, "CRITICAL", "xml-malformed", rel, getattr(exc, "position", (1, 1))[0],
                "Malformed AndroidManifest.xml: %s" % exc, "Fix manifest XML")
            mroot = None
        if mroot is not None:
            app = mroot.find("application")
            if app is not None:
                if app.get(AOSP_NS + "usesCleartextTraffic") == "true":
                    add(findings, "CRITICAL", "cleartext", rel, 1,
                        "usesCleartextTraffic=true", "Remove; use HTTPS or a dev-only network security config")
                if app.get(AOSP_NS + "allowBackup") == "true":
                    add(findings, "MEDIUM", "allow-backup", rel, 1,
                        "allowBackup=true", "Confirm sensitive data is excluded or disable backup",
                        "requires verification")
            for tag in ("activity", "service", "receiver", "provider"):
                for comp in mroot.iter(tag):
                    if comp.get(AOSP_NS + "exported") == "true":
                        add(findings, "HIGH", "exported-component", rel, 1,
                            "%s exported=true" % tag,
                            "Confirm intent validation or protect with a permission",
                            "requires verification")

    # 3. R references in Kotlin (best-effort, skips generated/theme)
    r_ref = re.compile(r"\bR\.(string|drawable|color|font|mipmap|layout|style|dimen|integer|bool|array)\.([A-Za-z_][A-Za-z0-9_]*)")
    declared = set()
    for dirpath, dirnames, filenames in os.walk(res_dir):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        folder = os.path.basename(dirpath).split("-")[0]
        for fn in filenames:
            if not fn.endswith(".xml"):
                continue
            try:
                r = ET.parse(os.path.join(dirpath, fn)).getroot()
            except ET.ParseError:
                continue
            if folder.startswith("values"):
                for child in r:
                    if child.get("name"):
                        declared.add((child.tag, child.get("name")))
            else:
                declared.add((folder, os.path.splitext(fn)[0]))
    missing = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if not fn.endswith(".kt"):
                continue
            path = os.path.join(dirpath, fn)
            rel = os.path.relpath(path, root)
            try:
                with open(path, "r", encoding="utf-8", errors="replace") as fh:
                    text = fh.read()
            except OSError:
                continue
            for m in r_ref.finditer(text):
                key = (m.group(1), m.group(2))
                if key not in declared:
                    missing.setdefault(key, []).append("%s:%d" % (rel, text.count("\n", 0, m.start()) + 1))
    for (kind, name), locs in sorted(missing.items()):
        add(findings, "CRITICAL", "missing-resource", locs[0], 1,
            "R.%s.%s not found in res/ (%d reference%s)" % (kind, name, len(locs), "" if len(locs) == 1 else "s"),
            "Add the resource or fix the reference; build will fail otherwise", "requires verification")

    order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3, "INFO": 4}
    findings.sort(key=lambda x: (order[x["severity"]], x["file"], x["rule"]))
    if as_json:
        print(json.dumps({"res_dir": res_dir, "findings": findings}, indent=1))
        return 2 if any(f["severity"] == "CRITICAL" for f in findings) else 0
    print("resource audit: %s, %d findings (static only; aapt/CI validation still required)" % (res_dir, len(findings)))
    for f in findings:
        print("  [%s] %s %s:%d %s (%s) -> %s" %
              (f["severity"], f["rule"], f["file"], f["line"], f["message"], f["status"], f["fix"]))
    return 2 if any(f["severity"] == "CRITICAL" for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
