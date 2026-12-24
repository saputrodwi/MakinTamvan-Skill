# Workflow and Modes

Shared by CREATE, RECONSTRUCT, FIX. Keep reads small: grep first, open files second.

## 1. Discover (read only what is needed)

Run these, do not dump whole files:

```
grep -rn "composeBom\|compose-bom\|androidx.compose" --include=*.kts --include=*.gradle --include=*.toml . | head -20
grep -rln "androidx.compose.material3" --include=*.kt . | head -5      # Material 3 in use?
grep -rln "androidx.compose.material\.\(Button\|Scaffold\|TopAppBar\)" --include=*.kt . | head -5   # Material 2 in use?
find . -name "Color.kt" -o -name "Theme.kt" -o -name "Type.kt" -o -name "Shape.kt" -o -name "Spacing.kt" -o -name "DESIGN.md" | head
grep -rn "NavHost\|navigation-compose\|composable(" --include=*.kt --include=*.kts . | head -5
```

Record: BOM version, M2 or M3 (never mix in new code), theme file locations, token objects, nav library, minSdk (dynamic color needs API 31+), whether `DESIGN.md` exists (if yes, obey it).

## 2. Brief

Ask only when the request is vague. Max 4 short questions, one message:

1. App mood or theme (calm, playful, techy, editorial, luxury, retro, tool-like)?
2. Light, dark, or both?
3. Dynamic color (Android 12+) yes or no?
4. Any brand color or font that must stay?

Extra optional prompts: main user and task of the screen, one primary action, reference apps they like. If the user already answered or the code answers it, skip and state your defaults instead.

## 3. Design decisions

Write these in the reply and in `DESIGN.md`:

- Palette: harmony type, why, dominant color, supporting, accent (`color-theory.md`).
- Fonts: 1 or 2 families, weights (`typography.md`).
- Shape scale 4/8/12/16/24 and spacing 4/8 grid (`layout-and-ux.md`).
- Icon family and style (`iconography.md`).

## 4. Checkpoint

Before multi-file edits, suggest (or run if the user agrees):

```
git checkout -b ui/makintamvan-<topic> && git add -A && git commit -m "checkpoint before UI work"
```

One bad CI run costs a full round trip, so rollback must be cheap.

## 5. Implement

Order: tokens (Color, Type, Shape, Spacing, Theme) then shared components then screens. Reuse what exists. Edit with minimal hunks. Never rewrite a working file just to restyle it.

## 6. Audit and 7. Visual review and 8. Report

Static pass: `scripts/audit.py` (plus `security_audit.py`, `accessibility_audit.py`, `resource_audit.py` when relevant), fix CRITICAL/HIGH, justify remaining findings, walk `regression-safety.md`, `performance-guidelines.md`, `android-compatibility.md`.

Post-implementation visual pass: `references/visual-review.md` — 15 points, label `source-code review` vs `screenshot review` (screenshot only if actually provided). Never claim runtime visuals without seeing them.

Then use the unified report template from SKILL.md with the CI risk note.

---

## Mode: CREATE

- Start from `assets/templates/` only if the project has no theme; adapt names and package.
- Build theme tokens first, then one shared scaffold, then screens.
- Design empty, loading, and error states with the screen, not later.
- Diff budget: one screen per pass when the app is large.

## Mode: RECONSTRUCT

- Keep behavior: same parameters, same callbacks, same state sources.
- Plan the theme change once (tokens), then convert screens one at a time, smallest-first.
- After each screen: audit, regression checklist. Do not batch the whole app.
- Replace hardcoded values with tokens as you touch a file, not in unrelated files.

## Mode: FIX

- Diff budget: fewest files, fewest lines. Do not restyle neighbors.
- Find the root cause first (constraints, modifier order, missing insets, contrast), then patch there.
- Typical fixes: modifier order, `weight` misuse, unbounded scroll, text clipping at 1.3x, touch target below 48dp, contrast, inconsistent token use.
- Do not refactor while fixing. Mention follow-ups in the report instead.

## Ambiguity rule

If mode or scope is unclear and a wrong guess is expensive (many files), ask one short question. Otherwise pick the safest mode (FIX over RECONSTRUCT) and say so.
