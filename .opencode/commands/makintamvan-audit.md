---
description: MakinTamvan - static UI audit of changed files (no edits)
---

Load the `makintamvan` skill. Run `python3` on the skill's `scripts/audit.py` (project path `.opencode/skills/makintamvan/scripts/audit.py`, or `~/.config/opencode/skills/makintamvan/scripts/audit.py` if installed globally) so it checks files changed in git. Also run `security_audit.py`, `accessibility_audit.py`, and `resource_audit.py` from the same `scripts/` folder when relevant (manifest/WebView/security, accessibility, resource names). If `python3` is missing, use the manual grep checks in `references/regression-safety.md`.

Report findings by severity (CRITICAL / HIGH / MEDIUM / LOW / INFO), file:line, status (`confirmed` or `requires verification`), impact, and concrete fix; collapse duplicates. Then walk `references/regression-safety.md`, `references/anti-slop-checklist.md`, and `references/visual-review.md` (source-code review only unless a screenshot is provided) against the changed files. Do NOT edit files, run builds, or claim runtime visuals/CI success. End with a CI risk note and reply in the user's language. Scope or extra instructions: $ARGUMENTS
