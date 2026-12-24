# Anti-Slop and Vulnerability Checklist (always active)

Run mentally on every task; `scripts/audit.py` automates the greppable parts.

## A. AI slop in UI and code

**Generic or templated look**
- [ ] Not the default purple Material gradient look; palette chosen on purpose (`color-theory.md`).
- [ ] No random gradients, glows, or blurs without a purpose.
- [ ] Gradients: at most ONE hero surface; stops computed from palette tokens and verified with `gradcheck.py` (`color-theory.md` § Gradient recipe); no purple/pink hero glow, no gradient cards, no multi-hue sweeps.
- [ ] Not "everything rounded and shadowed"; one radius scale, tonal surfaces over heavy shadows.
- [ ] Not the same card repeated for everything; vary structure by content (lists, rows, sections).
- [ ] No decoration that carries no meaning.

**Structure**
- [ ] No Box inside Box inside Box; no wrapper that adds nothing.
- [ ] Repeated UI extracted into one composable, not copy-pasted.
- [ ] No giant single-file screens: split by section when a file passes about 300 lines, only if touched.
- [ ] Reuse existing components before creating new ones.

**Junk**
- [ ] No "Lorem ipsum", fake data, `TODO`/`FIXME`, dead code, unused parameters/imports, commented-out blocks.

**Consistency**
- [ ] Same spacing, radius, colors, and fonts across screens; tokens, not magic numbers.
- [ ] No hardcoded colors, strings, or sizes in composables.

**Icons and text**
- [ ] No emoji or pictographs; no meaningless icons; icon-only buttons have a label or description where meaning is unclear.
- [ ] Menu/navigation icons form one coherent set (one family, one stroke weight, one file) — `iconography.md`.

**Over-engineering**
- [ ] No new abstraction, library, or architecture layer for a small UI change.

**Flexibility (quality guideline, not an absolute ban)**
- [ ] Design fits the app's function and identity: a music player is not a banking app, a downloader is not a social feed. A card or gradient is fine with a clear reason; do not force one template on every app.

## B. Breakage and vulnerability from UI changes

**Regression and crash risks**
- [ ] State wiring, click handlers, navigation untouched or verified.
- [ ] Empty/null states handled; no `!!`.
- [ ] No unbounded layouts, list key collisions, or heavy work in composition.
- [ ] No leaked `Context`/lambdas in `remember`.

**Security and privacy slips**
- [ ] No logging of sensitive data (tokens, emails, passwords, personal content) in `Log.*`/`println`.
- [ ] No secrets, API keys, or internal URLs added to strings or UI.
- [ ] No `android:usesCleartextTraffic="true"`; no new `exported="true"`; no new permissions.
- [ ] `WebView`: no `javaScriptEnabled = true` or `allowFileAccess` without need; no `addJavascriptInterface` for UI work.
- [ ] No automatic copy of user data to the clipboard; no sensitive text left in `Toast`/snackbar.
- [ ] Intents built from user input are explicit or validated; no `PendingIntent` mutable flags added; no unverified deep links.
- [ ] Sensitive fields: password inputs keep `visualTransformation`/`keyboardType = Password`; autofill and `FLAG_SECURE` settings untouched.
- [ ] No user-controlled strings used as `Uri`/file paths without validation.

**Accessibility**
- [ ] `contentDescription` kept or added; touch targets >= 48dp; contrast >= 4.5:1 text, 3:1 icons; text not clipped at 1.3x.

## Severity guide for the report

Use the unified scale from `SKILL.md`: **CRITICAL / HIGH / MEDIUM / LOW / INFO**. Every finding includes file:line, impact, concrete fix, and status `confirmed` or `requires verification`. Never call a heuristic match a confirmed vulnerability; prioritize by real impact and deduplicate repeats.
