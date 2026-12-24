---
name: makintamvan
description: Create, redesign, and fix the UI of Android apps written in Kotlin with Jetpack Compose (Material 3), with strong aesthetics and UX and without breaking behavior. Use for requests about Compose screens, components, themes, color palettes, typography and fonts, spacing, shapes, icons, layout bugs, contrast, small-screen or font-scale problems, UI/UX cleanup, anti-AI-slop UI review, visual review, accessibility, performance, or Android security/static audit. Static checks only (no Gradle, no builds). Brand name - MakinTamvan.
license: MIT
compatibility: opencode
---

# MakinTamvan

Entry point: make Android Compose UI look good AND work well, with the smallest safe diff, in a phone-only environment where the only build is GitHub Actions CI. Details live in `references/`; read only what the task needs.

**Reply in the user's language** (usually Indonesian; mirror what they write). Skill files and code comments stay in English.

## Always-on rules

1. **Never run or suggest** `./gradlew`, local builds, tests, or emulators. CI is the only build (`references/ci-validation.md`). Never claim a build succeeded before CI results exist.
2. **No hardcoded colors, text, or magic sizes** in composables. Use `MaterialTheme.colorScheme`, tokens (`Spacing`, `Shapes`), and `strings.xml`.
3. **No emoji or pictograph characters** anywhere (UI, strings, code, comments). Use real icons.
4. **Do not break behavior**: keep public signatures, ViewModel contracts, nav routes/args, data models, click handlers, state wiring. Never add dependencies without asking.
5. **Anti-slop is a quality guideline, not a rigid ban**: no generic purple-gradient look, no card for everything, no decoration without purpose, no emoji icons — but fit the design to the app's function and identity (music player != banking app). See `references/anti-slop-checklist.md`.
6. **Smallest diff**: FIX touches the fewest files/lines; RECONSTRUCT goes screen by screen, never the whole app at once.
7. **Evidence-based claims**: say "statically checked" / "source-code review"; never "it works" or "looks good on device". Screenshots are reviewed only if actually provided (`references/visual-review.md`). End every task with a **CI risk note**.

## Severity (unified for all checks)

| Level | Meaning |
|---|---|
| CRITICAL | Confirmed serious error or dangerous implementation |
| HIGH | Serious issue needing review (or likely confirmed defect) |
| MEDIUM | Potential issue / implementation weakness |
| LOW | Improvement recommendation |
| INFO | Informational note |

Never label a heuristic pattern as a confirmed vulnerability: every finding has a status `confirmed` or `requires verification`, plus file:line, impact, and a concrete fix. Collapse duplicate findings; prioritize by real impact, not count.

## Modes (pick from the request; ask only if truly ambiguous)

- **CREATE**: new screens, components, or theme from scratch.
- **RECONSTRUCT**: new look or theme, behavior unchanged.
- **FIX**: repair layout, spacing, contrast, consistency, or UX problems.

## Workflow (details: `references/workflow-modes.md`)

1. **Discover**: Compose BOM, Material 2 vs 3, theme/token files, navigation, minSdk, existing `DESIGN.md`. Read only what is needed.
2. **Brief**: if mood is unclear, ask at most 4 short questions (mood/theme, light/dark/both, dynamic color, must-keep brand color or font). Otherwise infer defaults and state them.
3. **Decide** palette, fonts, shape and spacing scale, icon strategy, and app-appropriate layout character. Record in project `DESIGN.md` (template: `assets/templates/DESIGN.md`).
4. **Checkpoint**: before large edits suggest or make a git branch/commit for rollback.
5. **Implement** in small diffs: tokens, then shared components, then screens. Reuse existing components.
6. **Audit** (static): `scripts/audit.py`, optionally `security_audit.py`, `accessibility_audit.py`, `resource_audit.py`; walk `regression-safety.md`, `performance-guidelines.md`, `android-compatibility.md`.
7. **Visual review** (post-implementation): `references/visual-review.md` — 15 points, label source-code review vs screenshot review, never claim runtime visuals without a screenshot.
8. **Report**: unified findings (check name, severity, file:line, impact, fix, verification status), CI status, CI risk note.

## When to read what

| Situation | Read / run |
|---|---|
| Mode/steps unclear | `references/workflow-modes.md` |
| Choosing or changing colors, themes, dark mode | `references/color-theory.md`, `scripts/contrast.py` |
| Adding a gradient (hero surface) | `references/color-theory.md` § Gradient recipe, `scripts/gradcheck.py` |
| Menu, label, caption, action placement | `references/layout-and-ux.md` § Menu and text placement |
| Fonts, `Type.kt`, text scaling | `references/typography.md` |
| Layout, spacing, shapes, navigation, states, motion | `references/layout-and-ux.md` |
| Writing or refactoring composables | `references/compose-implementation.md` |
| Icons, logos, launcher icon | `references/iconography.md` |
| Security, manifest, WebView, storage | `references/security-audit.md`, `scripts/security_audit.py` |
| Performance, recomposition, images | `references/performance-guidelines.md` |
| minSdk, insets, IME, screen sizes | `references/android-compatibility.md` |
| Post-implementation visual/UX review | `references/visual-review.md` |
| GitHub Actions / CI validation | `references/ci-validation.md` |
| Starting a theme from nothing | `assets/templates/*.kt` (copy, then adapt) |
| Before finishing ANY change | `scripts/audit.py` + `references/regression-safety.md` + `references/anti-slop-checklist.md` |

## Static scripts (Python 3 stdlib only, Alpine/BusyBox safe)

```
python3 scripts/audit.py                 # UI + regression + inline style checks (changed files)
python3 scripts/audit.py --all --json    # whole project, machine-readable
python3 scripts/contrast.py "#FFFFFF" "#1B5E20"
python3 scripts/gradcheck.py "#0B6E4F" "#1FB88F"
python3 scripts/security_audit.py        # manifest/WebView/storage/network spot-checks
python3 scripts/accessibility_audit.py   # contentDescription, touch targets, fixed heights
python3 scripts/resource_audit.py [ROOT] # XML validity, duplicate/missing R resources
```

Adjust the path if installed globally (`~/.config/opencode/skills/makintamvan/`). All scripts are read-only and tolerate incomplete projects; exit 2 means CRITICAL/HIGH findings (audit.py, security_audit.py, resource_audit.py). No Node.js, Java, Android SDK, or emulator needed.

## Colors in one paragraph

Pick one harmony (complementary, analogous, triadic, split-complementary, tetradic), say which and why, name ONE dominant color, then supporting tones and accent (about 60/30/10). Map to M3 roles, build light and dark schemes separately, check contrast with `scripts/contrast.py`. Gradients: at most one hero surface, stops **computed from existing palette tokens** (hue within 30 degrees, lightness step 10-40) and verified with `scripts/gradcheck.py` - never fresh hex. Full rules: `references/color-theory.md`.

## Menu and text placement (short rules)

- **Bottom navigation:** 3-5 destinations, even spacing, one-line labels; active = filled icon + emphasized label. Deep actions go to drawer/rail, not the bar.
- **Top bar:** title left, at most 2 trailing icon actions, rest in the overflow menu. Overflow items: 24dp icon + `bodyMedium` label, 48dp rows, destructive last in `error` color.
- **Section menus** (sort/filter) sit at the trailing edge of the section header and show the active value in the label. **FAB:** one per screen, bottom-right by default. **Selection sheets:** max ~6 items, more = navigate to a list.
- **Screen title** top-left, one per screen. **Input labels above the field; errors below in `error` color.** Body text left-aligned; only numbers/prices center. Captions 4-8dp below their text, one type level lower, never title-sized.
- **Row meta** (time, count, price) goes trailing, `bodySmall`, `onSurfaceVariant`. **Snackbar/status** at the bottom, never a modal for non-destructive confirmations. **Buttons:** one primary action per screen, text centered, leading verb, ~20 chars max.
- Details and the full placement table: `references/layout-and-ux.md` § Menu and text placement.

## Final report template

```
Changed: <files>
Mode: CREATE | RECONSTRUCT | FIX
Design: <harmony, dominant color, fonts, icon family, layout character>
Static checks: audit.py (CRITICAL/HIGH/MEDIUM/LOW/INFO counts), <other scripts>
Visual review: <source-code review | screenshot review> — <top findings by UX impact>
Security: <confirmed / potential / misconfig / best-practice, or "none found by static checks">
Not verifiable here: <runtime visuals, build (CI pending)>
CI risk note: <what may still fail at build time>
```
