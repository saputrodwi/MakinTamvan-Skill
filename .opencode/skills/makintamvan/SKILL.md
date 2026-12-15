---
name: makintamvan
description: Create, redesign, and fix the UI of Android apps written in Kotlin with Jetpack Compose (Material 3), with strong aesthetics and UX and without breaking behavior. Use for requests about Compose screens, components, themes, color palettes, typography and fonts, spacing, shapes, icons, layout bugs, contrast, small-screen or font-scale problems, UI/UX cleanup, and anti-AI-slop UI review. Static checks only (no Gradle, no builds). Brand name - MakinTamvan.
license: MIT
compatibility: opencode
---

# MakinTamvan

Purpose: make Android Compose UI look good AND work well, with the smallest safe diff, in an environment where the only build is GitHub Actions CI.

**Reply to the user in the user's language** (usually Indonesian; mirror what they write). All skill files and code comments stay in English.

## Always-on rules

1. **Never run or suggest** `./gradlew`, builds, tests, or emulators. Verify statically: read code, `grep`, run the scripts below.
2. **No hardcoded colors, text, or magic sizes** in composables. Use `MaterialTheme.colorScheme`, theme tokens (`Spacing`, `Shapes`), and `strings.xml`.
3. **No emoji or pictograph characters** anywhere (UI, strings, code, comments). Use real icons.
4. **Do not break behavior**: keep public signatures, ViewModel contracts, nav routes/args, data models, click handlers, state wiring. Never add dependencies without asking.
5. **Anti-slop is always active**: no generic purple-gradient look, no decoration without purpose, no nested-box soup, no placeholder junk. See `references/anti-slop-checklist.md`.
6. **Smallest diff**: FIX touches the fewest files/lines; RECONSTRUCT goes screen by screen, never the whole app at once.
7. **No overclaiming**: say "statically checked", never "it works". End every task with a short **CI risk note**.

## Modes (pick from the request; ask only if truly ambiguous)

- **CREATE**: new screens, components, or theme from scratch.
- **RECONSTRUCT**: new look or theme, behavior unchanged.
- **FIX**: repair layout, spacing, contrast, consistency, or UX problems.

## Workflow (details: `references/workflow-modes.md`)

1. **Discover**: Compose BOM, Material 2 vs 3, `Color.kt`/`Theme.kt`/`Type.kt`/`Shape.kt`, tokens, navigation, existing `DESIGN.md`. Read only what is needed.
2. **Brief**: if mood is unclear, ask at most 4 short questions (mood/theme, light/dark/both, dynamic color, must-keep brand color or font). Otherwise infer defaults and state them.
3. **Decide** palette, fonts, shape and spacing scale, icon strategy. Record in project `DESIGN.md` (template: `assets/templates/DESIGN.md`).
4. **Checkpoint**: before large edits suggest or make a git branch/commit for rollback.
5. **Implement** in small diffs: tokens, then shared components, then screens. Reuse existing components.
6. **Audit**: `python3 scripts/audit.py`, then `references/regression-safety.md` checklist.
7. **Report**: what changed, files, what could not be verified, CI risk note.

If `python3` is missing, run the same checks manually with `grep` following `references/anti-slop-checklist.md` and `references/regression-safety.md`.

## When to read what

| Situation | Read / run |
|---|---|
| Starting any task, unsure of mode or steps | `references/workflow-modes.md` |
| Choosing or changing colors, themes, dark mode | `references/color-theory.md`, `scripts/contrast.py` |
| Choosing fonts, editing `Type.kt`, text scaling | `references/typography.md` |
| Layout, spacing, shapes, navigation, small screens, states, motion | `references/layout-and-ux.md` |
| Writing or refactoring composables | `references/compose-implementation.md` |
| Touching icons, logos, launcher icon | `references/iconography.md` |
| Critiquing a screen before changing it | UX rubric in `references/layout-and-ux.md` |
| Starting a theme from nothing | `assets/templates/*.kt` (copy, then adapt to the project) |
| Before finishing ANY change | `scripts/audit.py` + `references/regression-safety.md` + `references/anti-slop-checklist.md` |

## Scripts (Python 3 stdlib only)

```
python3 .opencode/skills/makintamvan/scripts/audit.py            # changed files only
python3 .../audit.py --all                                        # whole project
python3 .../audit.py --json                                       # machine-readable
python3 .../contrast.py "#FFFFFF" "#1B5E20"                       # one pair
python3 .../contrast.py --scheme pairs.txt                        # many pairs
```

Adjust the path if the skill is installed globally (`~/.config/opencode/skills/makintamvan/`).

## Colors in one paragraph

Pick one harmony (complementary, analogous, triadic, split-complementary, tetradic), say which and why, name ONE dominant color, then supporting tones and accent (about 60/30/10). Map to M3 roles, build light and dark schemes separately, check contrast with `scripts/contrast.py`. Full rules: `references/color-theory.md`.

## Final report template

```
Changed: <files>
Mode: CREATE | RECONSTRUCT | FIX
Design: <harmony, dominant color, fonts, icon family>
Statically checked: audit.py (<n> errors, <n> warnings), regression checklist
Not verifiable here: <runtime visuals, build>
CI risk note: <what may still fail at build time>
```
