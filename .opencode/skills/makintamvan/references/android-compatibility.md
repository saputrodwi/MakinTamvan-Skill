# Android Compatibility Checklist

Companion to `performance-guidelines.md`: concrete device/API checks before calling a screen done. Static only — runtime behavior is verified by CI or the user's device.

## API level and build config

- [ ] Read `minSdk`, `targetSdk`, `compileSdk`, Compose BOM, and Kotlin version from `build.gradle(.kts)` / version catalog first.
- [ ] Every API used exists at `minSdk` (or is guarded). Dynamic color: API 31+. Themed icon `<monochrome>`: API 33+. POST_NOTIFICATIONS: API 33+.
- [ ] Material3 roles used (`surfaceContainer*` etc.) exist in the project's Material3 version.
- [ ] `@OptIn(ExperimentalMaterial3Api::class)` present where required.
- [ ] No new dependency added for a UI fix; no `material-icons-extended`.

## Insets, keyboard, orientation

- [ ] `Scaffold` with `contentWindowInsets = WindowInsets.safeDrawing` and `padding(innerPadding)` applied to content.
- [ ] Forms use `imePadding()`; keyboard never permanently covers input or primary action.
- [ ] 360x640dp: no horizontal scroll; long text wraps or ellipsizes.
- [ ] Landscape: scrollable, not clipped by insets; no portrait-only assumptions.
- [ ] 1.3x font scale: no fixed-height text containers; buttons and rows grow.
- [ ] Density: sizes in `dp`, text in `sp`, never raw `px`.

## Runtime and platform behavior

- [ ] Dangerous permissions: requested at runtime with a graceful denial state; no new permission for a visual change.
- [ ] Back navigation (`BackHandler` / nav controller) unchanged and works with predictive back.
- [ ] Locale/RTL: start/end padding where appropriate; strings in `strings.xml`.
- [ ] Adaptive launcher icon `<monochrome>` if launcher icon touched (safe zone 66dp of 108dp), otherwise untouched.
- [ ] No assumption that every screen has the same manifest flags, flavor, or CI workflow.

## Evidence discipline

- Say "compatible with minSdk X based on source" — never "tested on device" unless the user reports device results.
- Runtime visual checks belong to `visual-review.md` and require a screenshot or user confirmation.
