# Regression and Compile Safety

A bad change costs a full CI round trip. Run this checklist on EVERY UI change, before reporting.

## 1. Contracts (do not change for visual reasons)

- [ ] Public composable signatures, ViewModel contracts, navigation routes/arguments, data models are unchanged. If a change is truly unavoidable: say so explicitly and update every call site (`grep -rn "FunctionName(" --include=*.kt .`).
- [ ] Default parameter additions are fine (source compatible); removals/renames/reordering are not.

## 2. Symbols, imports, dependencies

- [ ] Every new import exists: grep the project or confirm the package for the project's Compose BOM version.
- [ ] Every referenced symbol is real (resource ids like `R.string.x`, `R.font.x`, `R.drawable.x`, token names, theme objects). Grep to confirm it exists and is spelled exactly.
- [ ] Any new library is **already** in `build.gradle(.kts)` or the version catalog. **Never add a dependency without asking the user.**
- [ ] `material-icons-extended` is large: do not add it. Prefer core icons or custom vectors (`iconography.md`).
- [ ] Material 2 vs 3 is consistent with the file/project (`androidx.compose.material` vs `material3`). Do not mix imports in one file.
- [ ] `@OptIn(ExperimentalMaterial3Api::class)` present where the API requires it; the BOM version supports the API used (newer container colors, `surfaceContainer*`, etc.).
- [ ] Kotlin syntax: balanced braces/parentheses, trailing lambdas, named args exist on the called function in this version.

## 3. Files and resources

- [ ] Never delete or rename resources, composables, or files still referenced. Grep first.
- [ ] New resource names are lowercase_with_underscores; no duplicate names in `strings.xml`/`colors.xml`; XML well-formed.
- [ ] Do not leave unused imports or dead code behind from the old UI.

## 4. Behavior intact

- [ ] Click handlers, state wiring, focus handling, back handling (`BackHandler`), permissions flows, IME actions unchanged.
- [ ] `rememberSaveable` kept where state must survive process death/rotation.
- [ ] Accessibility not reduced (contentDescription, roles, 48dp targets).
- [ ] Empty/loading/error branches still reachable and still handled.

## 5. Runtime traps

- [ ] No `!!` added, no `GlobalScope`, no `runBlocking`/`Thread.sleep` on main, no I/O in composition.
- [ ] Side effects only in `LaunchedEffect`/`DisposableEffect` with correct keys.
- [ ] Lists have stable `key`s; no key collisions (e.g. non-unique ids).
- [ ] No `LazyColumn` inside `verticalScroll` (infinite height crash); no `fillMaxSize()` inside scrolling parents; no unbounded height/width constraints.
- [ ] `weight` only on direct children of Row/Column.
- [ ] Modifier order correct (clip, background, clickable, then padding; size before padding when needed).
- [ ] No captured `Context`/`Activity` leaked via `remember`.

## 6. Build and shrink

- [ ] R8/ProGuard: fonts, drawables, and reflection-based items are not stripped; do not add reflection-dependent code. Do not touch `proguard-rules.pro` without need.
- [ ] No manifest changes unless required. If a manifest edit is needed: no new `uses-permission`, no `exported="true"` on new components, no `usesCleartextTraffic` change without asking.
- [ ] No Gradle edits for a visual change.

## 7. Run the audit

```
python3 scripts/audit.py                       # UI + code checks (CRITICAL/HIGH/MEDIUM/LOW/INFO)
python3 scripts/security_audit.py              # manifest / WebView / storage / network
python3 scripts/accessibility_audit.py         # contentDescription / touch targets / fixed heights
python3 scripts/resource_audit.py              # XML validity / duplicate & missing R resources
```

Fix CRITICAL/HIGH. For each MEDIUM/LOW/INFO, either fix or justify in the report. All scripts are stdlib-only, read-only, and tolerate incomplete projects. If python3 is unavailable, do these greps manually:

```
grep -rn "Color(0x\|#[0-9A-Fa-f]\{6\}" --include=*.kt --include=*.xml app/src | grep -v "ui/theme"
grep -rn "!!\|GlobalScope\|runBlocking\|Thread.sleep" --include=*.kt app/src
grep -rn "TODO\|FIXME\|Lorem" --include=*.kt --include=*.xml app/src
grep -rn "usesCleartextTraffic\|exported=\"true\"\|uses-permission" app/src/main/AndroidManifest.xml
```

## 8. CI risk note (mandatory last line of every task)

One to three short sentences: what could still fail at build time. Examples: "New `surfaceContainerLow` requires Material3 1.1+; BOM version not verified.", "Font files must be added to `res/font` by hand; build fails if names differ.", "Nothing risky beyond normal compile errors; statically checked only."
