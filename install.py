#!/usr/bin/env python3
"""MakinTamvan installer for opencode (Python 3.8+, standard library only).

Usage:
  python3 install.py                    install globally (~/.config/opencode)
  python3 install.py --project [PATH]   install into PATH/.opencode (default: .)
  python3 install.py --dry-run          show what would happen, change nothing
  python3 install.py --uninstall        remove only MakinTamvan files
  python3 install.py --update           git pull (if a git checkout), then reinstall
  python3 install.py --help

Only MakinTamvan's own files are copied or removed. Anything else is never
touched. A previous MakinTamvan install is moved to a backup first.
"""
import argparse
import os
import shutil
import subprocess
import sys
import time

# ---------------------------------------------------------------------------
# FOLDER NAME TABLE (edit here). kind -> candidate folder names, preferred first.
# The installer reuses whichever candidate already exists in the target;
# otherwise it creates the first one. Verified against opencode docs (V1/V2):
# plural names are current, singular names are legacy but still discovered.
# ---------------------------------------------------------------------------
FOLDERS = {
    "skill": ("skills", "skill"),
    "command": ("commands", "command"),
    "agent": ("agents", "agent"),
}
SKILL_NAME = "makintamvan"
COMMAND_FILES = ("makintamvan.md", "makintamvan-audit.md", "makintamvan-palette.md")
AGENT_FILES = ("makintamvan.md",)
BACKUP_DIR = ".makintamvan.bak"  # outside skills/ so opencode never scans it
MARKER = "makintamvan"  # lowercase text that proves a file is ours
# ---------------------------------------------------------------------------

HERE = os.path.dirname(os.path.abspath(__file__))


class InstallError(Exception):
    pass


def first_existing(base, names):
    for n in names:
        if os.path.isdir(os.path.join(base, n)):
            return n
    return None


def source_dir(kind):
    src_base = os.path.join(HERE, ".opencode")
    name = first_existing(src_base, FOLDERS[kind])
    if not name:
        raise InstallError("source folder for %s not found in %s" % (kind, src_base))
    return os.path.join(src_base, name)


def target_base(args):
    if args.project is not None:
        return os.path.join(os.path.abspath(args.project), ".opencode")
    xdg = os.environ.get("XDG_CONFIG_HOME")
    root = xdg if xdg else os.path.join(os.path.expanduser("~"), ".config")
    return os.path.join(root, "opencode")


def target_dir(base, kind):
    return os.path.join(base, first_existing(base, FOLDERS[kind]) or FOLDERS[kind][0])


def is_ours_file(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return MARKER in fh.read(4000).lower()
    except OSError:
        return False


def is_ours_skill(path):
    return is_ours_file(os.path.join(path, "SKILL.md"))


def plan_items(base):
    """Return list of (kind, src, dst, is_dir) for MakinTamvan's own items."""
    items = []
    items.append(("skill", os.path.join(source_dir("skill"), SKILL_NAME),
                  os.path.join(target_dir(base, "skill"), SKILL_NAME), True))
    csrc, cdst = source_dir("command"), target_dir(base, "command")
    for f in COMMAND_FILES:
        items.append(("command", os.path.join(csrc, f), os.path.join(cdst, f), False))
    asrc, adst = source_dir("agent"), target_dir(base, "agent")
    for f in AGENT_FILES:
        items.append(("agent", os.path.join(asrc, f), os.path.join(adst, f), False))
    for kind, src, _d, is_dir in items:
        if not os.path.exists(src):
            raise InstallError("missing source %s" % src)
    return items


def backup_path(base, dst):
    rel = os.path.relpath(dst, base)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    return os.path.join(base, BACKUP_DIR, stamp, rel)


def copy_tree(src, dst):
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".git"))


def install(args):
    base = target_base(args)
    items = plan_items(base)
    dry = args.dry_run
    print("target: %s%s" % (base, "  (dry run)" if dry else ""))
    done = []
    # Preflight: refuse BEFORE changing anything if a target is not ours.
    for kind, src, dst, is_dir in items:
        if os.path.exists(dst) or os.path.islink(dst):
            ours = is_ours_skill(dst) if is_dir else is_ours_file(dst)
            if not ours:
                raise InstallError("%s exists and is not MakinTamvan's; nothing was changed" % dst)
    for kind, src, dst, is_dir in items:
        if os.path.exists(dst) or os.path.islink(dst):
            bak = backup_path(base, dst)
            print("  backup  %s -> %s" % (dst, bak))
            if not dry:
                os.makedirs(os.path.dirname(bak), exist_ok=True)
                shutil.move(dst, bak)
        print("  install %s" % dst)
        if not dry:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if is_dir:
                copy_tree(src, dst)
            else:
                shutil.copy2(src, dst)
            done.append(dst)
    if dry:
        print("\nDry run only, nothing changed.")
        return
    for script in ("audit.py", "contrast.py", "gradcheck.py", "security_audit.py", "accessibility_audit.py", "resource_audit.py"):
        p = os.path.join(target_dir(base, "skill"), SKILL_NAME, "scripts", script)
        try:
            os.chmod(p, 0o755)
        except OSError:
            pass
    print("\nInstalled %d items (%s)." % (len(done), "skill, 3 commands, 1 agent"))
    print("\nNext steps:")
    print("  1. Restart opencode (or start a new session).")
    print("  2. Type / and look for makintamvan, makintamvan-audit, makintamvan-palette.")
    print("  3. Type @ and look for makintamvan (subagent).")
    print("  4. Try: /makintamvan redesign the home screen, calm theme")


def uninstall(args):
    base = target_base(args)
    dry = args.dry_run
    print("target: %s%s" % (base, "  (dry run)" if dry else ""))
    removed = 0
    candidates = []
    for name in FOLDERS["skill"]:
        candidates.append((os.path.join(base, name, SKILL_NAME), True))
    for name in FOLDERS["command"]:
        candidates += [(os.path.join(base, name, f), False) for f in COMMAND_FILES]
    for name in FOLDERS["agent"]:
        candidates += [(os.path.join(base, name, f), False) for f in AGENT_FILES]
    for path, is_dir in candidates:
        if not (os.path.exists(path) or os.path.islink(path)):
            continue
        ours = is_ours_skill(path) if is_dir else is_ours_file(path)
        if not ours:
            print("  skip    %s (not MakinTamvan's)" % path)
            continue
        print("  remove  %s" % path)
        removed += 1
        if not dry:
            if is_dir and not os.path.islink(path):
                shutil.rmtree(path)
            else:
                os.remove(path)
    if removed == 0:
        print("Nothing to remove.")
    elif dry:
        print("\nDry run only, nothing changed.")
    else:
        print("\nRemoved %d items. Backups (if any) stay in %s" % (removed, os.path.join(base, BACKUP_DIR)))


def update():
    if not os.path.isdir(os.path.join(HERE, ".git")):
        print("update: not a git checkout, skipping git pull.")
        return
    print("update: git pull --ff-only")
    try:
        r = subprocess.run(["git", "pull", "--ff-only"], cwd=HERE, timeout=120)
    except (OSError, subprocess.SubprocessError) as exc:
        raise InstallError("git pull failed: %s" % exc)
    if r.returncode != 0:
        raise InstallError("git pull exited with code %d" % r.returncode)


def main(argv):
    p = argparse.ArgumentParser(description="Install MakinTamvan for opencode.")
    p.add_argument("--project", nargs="?", const=".", default=None, metavar="PATH",
                   help="install into PATH/.opencode (default PATH: current directory)")
    p.add_argument("--dry-run", action="store_true", help="show actions, change nothing")
    p.add_argument("--uninstall", action="store_true", help="remove only MakinTamvan files")
    p.add_argument("--update", action="store_true", help="git pull (if git checkout), then reinstall")
    args = p.parse_args(argv)
    try:
        if args.uninstall:
            uninstall(args)
            return 0
        if args.update:
            update()
        install(args)
        return 0
    except InstallError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    except OSError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
