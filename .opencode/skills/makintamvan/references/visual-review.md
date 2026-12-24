# Visual Review (post-implementation)

Static analysis passing does **not** mean the UI looks good. This is a separate pass after implementation, focused on aesthetics, consistency, and UX.

## Screenshot reality

- There is **no local Android Studio or emulator**. Screenshots are analyzed **only** if the user provides them or CI artifacts contain them.
- Do **not** assume runtime screenshots are available. If none exist, evaluate from source code and layout structure and label it **source-code review**, never "runtime visual check".
- Always separate:
  - `Source-code review`: what the layout/theme code implies.
  - `Runtime visual verification`: only when you actually saw a screenshot (say where it came from).
- Never claim "I checked how it looks" if you only read code.

## What to evaluate (15 points)

1. Visual hierarchy — primary action and key info obvious in ~3 seconds.
2. Alignment and consistency — same grid, same padding, same icon size/family.
3. Spacing and density — 4/8dp grid, related items close, sections apart.
4. Whitespace utilization — breathing room without wasted empty screens.
5. Typography hierarchy — one title level, clear type scale, no competing big labels.
6. Color contrast — >= 4.5:1 text, >= 3:1 icons/essential borders (`contrast.py`).
7. Component consistency — same component type = same radius/height/behavior.
8. Responsive layout — 360dp width, no horizontal scroll, landscape scrollable.
9. Small-screen adaptability — 640dp height, 1.3x font scale, no clipped text.
10. Empty states — message + one action, not a blank screen.
11. Loading states — progress/skeleton after 300ms, no fake data.
12. Error states — plain reason + retry, not a crash or silent blank.
13. Success states — visible feedback (snackbar/toast/inline), not a modal for trivial actions.
14. Accessibility — contentDescription, 48dp targets, semantics/roles, contrast.
15. Consistency with app identity — palette, icon grammar, and layout fit the app's character (`anti-slop-checklist.md` flexibility rule).

## Finding format

Every finding includes:

- **Problem**: what is wrong.
- **UX impact**: how it affects the user (confusion, mis-tap, unreadable, clipped, etc.).
- **Component / file**: `path:line` or composable name.
- **Recommendation**: concrete change (token, modifier, state branch).
- **Status**: `confirmed` (seen in screenshot or unambiguous in code) or `requires verification` (runtime-dependent).

Prioritize by real UX impact, not by number of findings. Collapse repeats of the same issue into one finding with locations.

## Source-code-only checklist (when no screenshot)

- [ ] `Scaffold` + `contentWindowInsets = WindowInsets.safeDrawing`; `imePadding()` on forms.
- [ ] One `LazyColumn` per screen, `contentPadding` + `verticalArrangement`, no nested vertical scroll.
- [ ] All 4 states present (loading / empty / error / content) for list screens.
- [ ] `maxLines` + `overflow = TextOverflow.Ellipsis` on row titles; no fixed-height text boxes.
- [ ] Touch targets >= 48dp; `minimumInteractiveComponentSize()` on small custom clickables.
- [ ] Colors from `MaterialTheme.colorScheme`; contrast verified for the actual pairs used.
- [ ] Icons from one family, `contentDescription` present where meaningful.
- [ ] Menu/text placement matches `layout-and-ux.md` § Menu and text placement.
- [ ] Gradient (if any) is the single hero surface, stops verified by `gradcheck.py`.

Output of this pass is a **visual review section** in the final report, clearly labeled `source-code review` or `screenshot review`, with findings ranked. Do not merge it silently into the static-analysis count.
