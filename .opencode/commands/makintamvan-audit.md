---
description: MakinTamvan - static UI audit of changed files (no edits)
---

Load the `makintamvan` skill. Run `python3` on the skill's `scripts/audit.py` (project path `.opencode/skills/makintamvan/scripts/audit.py`, or `~/.config/opencode/skills/makintamvan/scripts/audit.py` if installed globally) so it checks files changed in git. If `python3` is missing, use the manual grep checks in `references/regression-safety.md`.

Report errors first, then warnings, with file:line. Then walk `references/regression-safety.md` and `references/anti-slop-checklist.md` against the changed files. Do NOT edit files and do NOT run builds. Reply in the user's language. Scope or extra instructions: $ARGUMENTS
