# Performance and Android Compatibility

Keep the UI light and compatible with the project's actual `minSdk` / `targetSdk` and screen sizes. Do not add a dependency for something a built-in API can do.

## Performance

- **Recomposition**: pass stable types (primitives, `String`, `@Immutable`/`@Stable`); avoid allocating new lambdas/objects in hot composition paths; read frequently changing state as late as possible (`Modifier.graphicsLayer { alpha = ... }`). Do not micro-optimize without evidence.
- **Unstable parameters**: avoid passing `List<T>` built inline, mutable state holders, or `Context`/`Activity` into reused composables. Hoist state to the lowest common parent.
- **Lazy lists**: stable `key = { it.id }`, `contentType` when item layouts differ, keep item composables cheap, no heavy work or image decoding in composition.
- **Images**: load off the main thread with the project's existing image loader (do not add `Coil`/`Glide` just for a UI fix); size bitmaps to the display size, avoid huge decoded images in lists, cache appropriately.
- **Main thread**: no I/O, JSON parsing of large payloads, or DB access in composition; use `LaunchedEffect`/`viewModelScope` with Dispatchers.IO.
- **Expensive calculations**: `remember(keys)` / `derivedStateOf` for derived values that depend on frequently changing state; never `!!` or `Thread.sleep` in UI.
- **Hierarchy depth**: collapse no-op `Box`/`Column` wrappers; prefer `Modifier` over nested containers.
- **State hoisting**: hoist only when shared or needed for stability; excessive hoisting adds plumbing without benefit.

Static smoke checks (best-effort, not proof): `scripts/audit.py` flags `!!`, `GlobalScope`, `runBlocking`, `lazy-no-key`, `lazy-in-scroll`.

## Android compatibility

- **minSdk**: check `build.gradle(.kts)` before using APIs. Dynamic color = API 31+; `WindowInsets` / edge-to-edge behavior differs across API levels; `Material3` `surfaceContainer*` requires a sufficiently new Material3 version.
- **Deprecated APIs**: avoid newly deprecated Compose/Material APIs when a supported replacement exists in the project's BOM version.
- **Runtime permissions**: dangerous permissions require runtime requests and graceful denial states; a UI change must not introduce a new permission (`regression-safety.md`).
- **Edge-to-edge / insets**: `Scaffold(contentWindowInsets = WindowInsets.safeDrawing)` + `padding(innerPadding)`; `imePadding()` on forms; do not hide content under status/nav bars or keyboard.
- **Screen sizes and density**: 360x640dp minimum; no horizontal scroll; landscape content scrollable; test mentally at 1.3x font scale and on low-density screens; use `dp`/`sp`, never px.
- **Android version-specific behavior**: back handling (`BackHandler`), predictive back, themed icons (API 33+ adaptive `<monochrome>`), notification permission (API 33+), storage restrictions (API 29+ scoped storage).
- **Locale**: user-facing text via `strings.xml`; support RTL by using start/end padding instead of left/right where the project does.

## Rule of thumb

Use the platform/Compose API already available in the project first. A new library is a last resort and requires asking the user.
