#!/usr/bin/env python3
"""Android security static spot-checks (Python 3 stdlib only, no builds).

Usage:
  security_audit.py          changed files (or --all)
  security_audit.py PATH...
  security_audit.py --json

Checks greppable patterns only. A clean result means "no greppable pattern
found", NOT "the app is secure". See references/security-audit.md.
"""
import json
import os
import re
import sys

SKIP_DIRS = {".git", "build", ".gradle", ".idea", "node_modules", ".opencode", ".claude", "out", "generated", ".cxx"}
EXTS = (".kt", ".xml")
MAX_BYTES = 1000000

# id -> (severity, category, status, description, fix)
RULES = {
    "cleartext-manifest": ("CRITICAL", "confirmed vulnerability", "confirmed",
                           "usesCleartextTraffic=true in AndroidManifest.xml",
                           "Remove it; use HTTPS or a dev-only network security config"),
    "manifest-exported": ("HIGH", "security misconfiguration", "requires verification",
                          "exported=\"true\" in manifest",
                          "Set exported=false for internal components or protect with a signature permission"),
    "allow-backup": ("MEDIUM", "security misconfiguration", "requires verification",
                     "android:allowBackup=true in manifest",
                     "Confirm sensitive data is excluded via fullBackupContent or disable backup"),
    "dangerous-permission": ("MEDIUM", "best-practice recommendation", "requires verification",
                             "Sensitive permission declared",
                             "Verify runtime request and justification; remove if unnecessary"),
    "webview-js": ("HIGH", "potential vulnerability", "requires verification",
                   "WebView javaScriptEnabled = true",
                   "Confirm it is needed; restrict URLs with shouldOverrideUrlLoading"),
    "js-bridge": ("CRITICAL", "confirmed vulnerability", "requires verification",
                  "addJavascriptInterface in WebView",
                  "Remove for UI work; if required, expose only minimal safe methods on trusted origins"),
    "webview-file-access": ("HIGH", "potential vulnerability", "requires verification",
                            "WebView file/content access enabled",
                            "Disable allowFileAccess/allowContentAccess/allowUniversalAccessFromFileURLs unless required"),
    "unsafe-trust": ("CRITICAL", "confirmed vulnerability", "requires verification",
                     "Custom TrustManager / HostnameVerifier override",
                     "Do not bypass certificate/hostname validation"),
    "insecure-prefs": ("HIGH", "confirmed vulnerability", "confirmed",
                       "SharedPreferences opened with MODE_WORLD_READABLE or MODE_WORLD_WRITEABLE",
                       "Use Context.MODE_PRIVATE"),
    "log-sensitive": ("HIGH", "potential vulnerability", "requires verification",
                      "Log/print mentions sensitive data",
                      "Remove secret/PII values from logs"),
    "clipboard-auto": ("MEDIUM", "best-practice recommendation", "requires verification",
                       "ClipboardManager used near UI code",
                       "Ensure copy is user-initiated and does not expose sensitive data"),
    "file-uri": ("MEDIUM", "potential vulnerability", "requires verification",
                 "file:// URI construction",
                 "Use FileProvider and validate paths against traversal"),
    "object-deserialization": ("HIGH", "potential vulnerability", "requires verification",
                               "ObjectInputStream / readObject on untrusted input",
                               "Use typed JSON decoding instead of Java serialization"),
    "pending-intent": ("MEDIUM", "security misconfiguration", "requires verification",
                       "PendingIntent without explicit mutability flag",
                       "Set FLAG_IMMUTABLE (or FLAG_MUTABLE + explicit ComponentName)"),
    "deep-link": ("MEDIUM", "potential vulnerability", "requires verification",
                  "Deep link / intent-filter data scheme in manifest",
                  "Validate host, path, and params; never trust extras as identity"),
    "debug-impl": ("INFO", "best-practice recommendation", "requires verification",
                   "debugImplementation dependency",
                   "Confirm it is not used in release builds"),
}

DANGEROUS_PERMS = re.compile(r"android:name\s*=\s*\"android\.permission\.(CAMERA|RECORD_AUDIO|ACCESS_FINE_LOCATION|ACCESS_COARSE_LOCATION|READ_EXTERNAL_STORAGE|WRITE_EXTERNAL_STORAGE|POST_NOTIFICATIONS|QUERY_ALL_PACKAGES|READ_CONTACTS|READ_SMS|ACCESS_BACKGROUND_LOCATION)\"")
LOG_RE = re.compile(r"\b(?:Log\.[dviwe]|println|System\.out\.print)\(.*(password|passwd|token|secret|apikey|credential|authorization)", re.I)


def run_git(args, cwd):
    try:
        import subprocess
        p = subprocess.run(["git"] + args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           universal_newlines=True, timeout=20)
        return p.stdout if p.returncode == 0 else None
    except (OSError, ImportError, Exception):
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


def scan_file(rel, text):
    hits = []
    low = "/" + rel.replace("\\", "/").lower()
    is_manifest = os.path.basename(rel) == "AndroidManifest.xml"
    is_kt = rel.endswith(".kt")

    def add(rule, off):
        sev, cat, status, desc, fix = RULES[rule]
        hits.append({"file": rel, "line": text.count("\n", 0, off) + 1, "rule": rule,
                     "severity": sev, "category": cat, "status": status,
                     "message": desc, "fix": fix})

    if is_manifest:
        for pat, rule in ((r"usesCleartextTraffic\s*=\s*\"true\"", "cleartext-manifest"),
                          (r"exported\s*=\s*\"true\"", "manifest-exported"),
                          (r"allowBackup\s*=\s*\"true\"", "allow-backup"),
                          (r"<data\s+[^>]*android:scheme=", "deep-link")):
            for m in re.finditer(pat, text):
                add(rule, m.start())
        for m in DANGEROUS_PERMS.finditer(text):
            add("dangerous-permission", m.start())

    if is_kt:
        kt_pats = (
            (r"javaScriptEnabled\s*=\s*true", "webview-js"),
            (r"addJavascriptInterface\s*\(", "js-bridge"),
            (r"allow(?:FileAccess|ContentAccess|UniversalAccessFromFileURLs)\s*=\s*true", "webview-file-access"),
            (r"object\s*:\s*X509TrustManager|override\s+fun\s+checkServerTrusted|override\s+fun\s+verify\s*\(", "unsafe-trust"),
            (r"MODE_WORLD_(?:READABLE|WRITEABLE)", "insecure-prefs"),
            (r"ClipboardManager|setPrimaryClip\s*\(", "clipboard-auto"),
            (r"\"file://", "file-uri"),
            (r"ObjectInputStream|readObject\s*\(", "object-deserialization"),
            (r"PendingIntent\.(?:getActivity|getBroadcast|getService)\s*\(", "pending-intent"),
            (r"debugImplementation", "debug-impl"),
        )
        for pat, rule in kt_pats:
            for m in re.finditer(pat, text):
                add(rule, m.start())
        for m in LOG_RE.finditer(text):
            add("log-sensitive", m.start())
    else:
        if "debugImplementation" in text:
            for m in re.finditer(r"debugImplementation", text):
                add("debug-impl", m.start())

    # Dedupe identical rule per file
    seen = set()
    uniq = []
    for h in hits:
        key = (h["rule"], h["file"])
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
        return 2 if any(f["severity"] in ("CRITICAL", "HIGH") for f in findings) else 0
    print("security audit: %d files, %d findings (static spot-check only; NOT a security guarantee)" %
          (len(files), len(findings)))
    for f in findings:
        print("  %s:%d  [%s] %s / %s (%s)" %
              (f["file"], f["line"], f["severity"], f["rule"], f["category"], f["status"]))
        print("      %s -> %s" % (f["message"], f["fix"]))
    return 2 if any(f["severity"] in ("CRITICAL", "HIGH") for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
