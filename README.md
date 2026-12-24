# MakinTamvan

An opencode skill that helps an AI agent **create, redesign, and fix the UI of Android apps** (Kotlin + Jetpack Compose) with good aesthetics and good UX, without breaking the app.

Built for phone-only development (Acode + Alpine + GitHub Actions CI): **no Gradle, no builds, no emulator**. Every check is static (grep and small stdlib-only Python scripts).

## Install (one line)

```sh
curl -fsSL https://raw.githubusercontent.com/saputrodwi/MakinTamvan-Skill/main/install.sh | sh
```

That's it. It downloads the latest version into a temp dir, installs, and cleans up. **The same one-liner later = update** (re-download + reinstall; previous files are backed up to `.makintamvan.bak/` first).

Into one project instead of global:

```sh
curl -fsSL https://raw.githubusercontent.com/saputrodwi/MakinTamvan-Skill/main/install.sh | sh -s -- --project /path/to/your/app
```

Uninstall:

```sh
curl -fsSL https://raw.githubusercontent.com/saputrodwi/MakinTamvan-Skill/main/install.sh | sh -s -- --uninstall
```

Options: `--dry-run` (preview), `--uninstall`, `--project [PATH]`, `--help` (after `sh -s --`). Works on busybox/Alpine (git, or curl + tar fallback).

## Install (manual, if you prefer a clone)

```bash
git clone --depth 1 https://github.com/saputrodwi/MakinTamvan-Skill.git
cd MakinTamvan-Skill && python3 install.py
```

Global installs go to `~/.config/opencode` (or `$XDG_CONFIG_HOME/opencode`).

The installer never overwrites or deletes files that are not MakinTamvan's. A previous MakinTamvan install is moved to `.makintamvan.bak/` first. It reuses existing `skills|skill`, `commands|command`, `agents|agent` folders in the target (table at the top of `install.py`).

Manual alternative: copy the repo's `.opencode/` folder contents into your project's `.opencode/` or into `~/.config/opencode/`.

## Use

| How | Example |
|---|---|
| Automatic skill | "Rapikan layar player, tema gelap neon" (the skill loads on Compose UI requests) |
| Slash command | `/makintamvan redesign the player screen, dark neon theme` |
| Audit only | `/makintamvan-audit` |
| Palettes only | `/makintamvan-palette finance app, calm and trustworthy` |
| Subagent | `@makintamvan fix the cramped spacing on the settings screen` |

Continue the latest session with `opencode -c`.

The agent replies in your language (Indonesian stays Indonesian); the skill files are English.

## Modes

- **CREATE**: new screens, components, theme.
- **RECONSTRUCT**: new look, same behavior, screen by screen.
- **FIX**: smallest safe diff for layout, contrast, spacing, UX bugs.

Every task ends with a report and a **CI risk note** (what a static check cannot prove).

## Repository tree

```
MakinTamvan-Skill/
  README.md
  install.sh
  install.py
  .opencode/
    skills/makintamvan/
      SKILL.md
      references/  workflow-modes, color-theory, typography, layout-and-ux,
                   iconography, compose-implementation, regression-safety,
                   anti-slop-checklist, security-audit, visual-review,
                   performance-guidelines, android-compatibility, ci-validation
      scripts/     audit.py, contrast.py, gradcheck.py, security_audit.py,
                   accessibility_audit.py, resource_audit.py
      assets/templates/  Color.kt Type.kt Shape.kt Spacing.kt Theme.kt
                         Components.kt DESIGN.md
    commands/      makintamvan.md, makintamvan-audit.md, makintamvan-palette.md
    agents/        makintamvan.md
```

## Scripts

(Paths are relative to the repo root after cloning; the same files also exist in any installed target under `skills/makintamvan/scripts/`.)

```
python3 .opencode/skills/makintamvan/scripts/audit.py          # changed files
python3 .opencode/skills/makintamvan/scripts/audit.py --all    # whole project
python3 .opencode/skills/makintamvan/scripts/audit.py --json
python3 .opencode/skills/makintamvan/scripts/contrast.py "#FFFFFF" "#0B6E4F"
python3 .opencode/skills/makintamvan/scripts/contrast.py --scheme pairs.txt
python3 .opencode/skills/makintamvan/scripts/gradcheck.py "#0B6E4F" "#1FB88F"
python3 .opencode/skills/makintamvan/scripts/security_audit.py
python3 .opencode/skills/makintamvan/scripts/accessibility_audit.py
python3 .opencode/skills/makintamvan/scripts/resource_audit.py
```

Python 3.8+, standard library only. All scripts are read-only, Alpine/BusyBox compatible, and tolerate incomplete projects. Findings use CRITICAL / HIGH / MEDIUM / LOW / INFO with `confirmed` or `requires verification` status and a concrete fix.

## Notes

- The `@makintamvan` agent denies Gradle, emulator, and adb commands via permissions.
- Skill names must be lowercase with hyphens and match the folder name, hence `makintamvan`.
