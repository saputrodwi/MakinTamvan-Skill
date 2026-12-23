# Layout, Shapes, Spacing, and UX

Aesthetics must never make UX worse. When they conflict, UX wins.

## Shapes

- One small radius scale, defined once in `Shape.kt`: **4 / 8 / 12 / 16 / 24 dp** (extraSmall to extraLarge). Pill (`CircleShape` / 50%) only for chips, badges, FABs where intentional.
- No gimmicky shapes: no random cut corners, no custom clip paths on content, no asymmetric radii without a reason, no shape that shrinks a touch target or clips text.
- Same component type = same radius everywhere (all cards 12dp, all buttons 12dp or pill, never mixed).
- Use `MaterialTheme.shapes.*`, not inline `RoundedCornerShape(13.dp)`.

## Spacing (4dp / 8dp grid)

Tokens in `Spacing.kt`: `xxs=2, xs=4, sm=8, md=12, lg=16, xl=24, xxl=32, huge=48`. Screen horizontal padding 16dp (20 or 24 for roomy themes). Vertical gaps between sections 24dp, between related items 8dp. Never magic numbers like `13.dp` or `7.dp`.

## Proportions and navigation rules

- **Touch targets >= 48x48dp** (use `minimumInteractiveComponentSize()` or `Modifier.sizeIn(minWidth = 48.dp, minHeight = 48.dp)`); visual icon can be 24dp inside it.
- **Bottom navigation: 3 to 5 destinations**, icon + label, consistent icon style. More than 5: use a drawer or rail, or group items.
- **One primary action per screen**, visually dominant (filled button / FAB). Secondary actions tonal or outlined; tertiary text buttons.
- **Thumb reach**: primary actions in the lower half; destructive actions away from frequent taps and confirmed.
- **Top bar**: one height across screens (`TopAppBar` default 64dp), title `titleLarge`, max 2 trailing actions, others in an overflow menu.
- **List items**: consistent heights (one-line 56dp, two-line 72dp, three-line 88dp), leading 40dp avatar/icon, 16dp side padding.
- **Hierarchy**: size, weight, and color show importance; do not use more than 3 emphasis levels per screen.
- **Elevation/tonal**: prefer tonal surfaces (`surfaceContainer*`) over heavy shadows. Max 2 elevation levels on one screen.
- **Icons and labels**: same icon size within a context (24dp default, 20dp dense), consistent stroke/fill family.
- **Dialogs and sheets**: one clear confirm action, cancel always available, no more than two buttons.

## Menu and text placement

Where each menu and text element goes. When a screen violates this, that is a FIX item.

### Menus

| Element | Placement | Details |
|---|---|---|
| Bottom navigation | Bottom, full width, 3-5 items, evenly spaced | One-line labels; active = filled icon + emphasized label; deep actions go to drawer/rail |
| Top bar actions | Trailing, max 2 icon actions | Rest in the overflow menu; never mix text buttons with icon actions as peers |
| Overflow menu items | 48dp row, icon leading 24dp, 8dp gap | `bodyMedium` label left-aligned; groups split by 8dp + 12sp uppercase label; destructive items last, `error` color |
| Drawer menu | Groups: "Browse", "Settings", "Account" style | Section label 12sp `onSurfaceVariant` uppercase, items per row spec above; single selection = `selected` container tint |
| Section menu (sort/filter) | Trailing edge of the section header row | Label shows the ACTIVE value ("Sort: Newest"), not just an icon |
| FAB | One per screen, bottom-right (bottom-center only for sheet-style media actions) | Never stacked on another FAB; one action |
| Selection sheet | `ModalBottomSheet`/`DropdownMenu`, max ~6 items | More items = navigate to a full list screen; confirm action at the bottom |

- Icon-only menu buttons need a `contentDescription` and a visible label next to them when meaning is unclear (bottom nav: labels always on).
- Menu items never carry gradients or two colors; tint = `onSurfaceVariant`, selected = `primary`.

### Text

| Element | Placement | Details |
|---|---|---|
| Screen title | Top-left, one per screen | `titleLarge`/`headlineSmall` max; no second big title in scroll content (use `titleLarge` section headers instead) |
| Section header | Above the section, 24dp gap from previous section | `titleMedium`, optionally trailing action in the same row |
| Input label | Above the field | 4-8dp gap to the field; errors below the field in `error` color, never inside the field text |
| Body copy | Left-aligned | Only numbers/prices/timers center-aligned; never center body paragraphs |
| Caption/subtitle | 4-8dp below its text, one type level lower | Never the same size as the title it belongs to |
| List row | Title `bodyLarge` + caption `bodyMedium` on separate lines, 4dp gap | Trailing meta (time, count, price) right-aligned `bodySmall` `onSurfaceVariant`; one-line rows use `maxLines = 1` + ellipsis |
| Button text | Centered, leading verb, <= ~20 chars | "Save changes", "Delete item"; one primary button per screen |
| Status messages | Snackbar at bottom for transient success/info; inline above the affected field for form errors | No modals for non-destructive confirmations |
| Line length | 360dp width wraps at ~40-60 chars | Constrain with `widthIn` only when necessary; no manual spacing tricks |

- Text is never clipped: no fixed-height text containers; at 1.3x font scale rows grow instead of cutting.
- If two labels fight for the same slot, keep the action-critical one and demote the other one level down; do not stack same-level text.

## Small-screen-first checks (360x640dp)

Static mental checks for every screen:

1. Fits 360dp width without horizontal scroll; long text wraps or ellipsizes.
2. Content scrolls when taller than 640dp; the primary action is still reachable (sticky bottom bar or inside scroll with space).
3. Font scale 1.3x: no fixed-height text containers, nothing clipped, buttons grow.
4. Landscape: content scrollable, not cut by insets; do not lock to portrait layout assumptions.
5. Edge-to-edge: handle insets with `Scaffold` padding, `WindowInsets.systemBars`, `imePadding()` for forms; never let content hide under the status bar, navigation bar, or keyboard.

```kotlin
Scaffold(
    topBar = { /* ... */ },
    contentWindowInsets = WindowInsets.safeDrawing,
) { padding ->
    LazyColumn(
        modifier = Modifier.fillMaxSize().padding(padding),
        contentPadding = PaddingValues(Spacing.lg),
        verticalArrangement = Arrangement.spacedBy(Spacing.sm),
    ) { /* items */ }
}
```

## Motion

- Subtle, purposeful, cheap: `animateColorAsState`, `animateFloatAsState`, `AnimatedVisibility` with 150 to 250 ms and standard easing.
- No infinite animations for decoration (battery). Loading indicators only while loading.
- Respect reduced motion: if the project has a setting or `Settings.Global.ANIMATOR_DURATION_SCALE` handling, honor it; otherwise keep animations short and optional.
- Do not animate layout in long lists.

## States (design all of them)

Every list/screen has: **loading** (skeleton or progress, after 300 ms), **empty** (message + one action), **error** (plain reason + retry), **content**. Use `assets/templates` `EmptyState` skeleton. No fake data left in.

```kotlin
when (state) {
    UiState.Loading -> LoadingView()
    is UiState.Error -> ErrorView(state.message, onRetry)
    is UiState.Content -> if (state.items.isEmpty()) EmptyView(onAdd) else ItemList(state.items)
}
```

(Use the project's real state types; do not invent new ones for a visual change.)

## UX review rubric (use before changing a screen)

Score each 0 to 2, note fixes:

| Criterion | Question |
|---|---|
| Hierarchy | Is the primary action and key info obvious in 3 seconds? |
| Consistency | Same spacing, radius, type, icon style as other screens? |
| Feedback | Do taps, loading, success, error give visible feedback? |
| Error prevention | Are destructive actions confirmed or undoable? Input validated early? |
| Reachability | Are frequent actions within thumb reach at 360x640? |
| Readability | Contrast >= 4.5:1, text >= 12sp, 1.3x font safe? |
| Density | Enough whitespace, no wall of controls? |

Report the lowest-scoring items first; fix those within the diff budget.

## Design brief questions (when the request is vague)

Who uses it and when (one hand, outdoors, at night)? Core task of this screen? Mood in three words? Light, dark, both? Dynamic color? Brand color or font to keep? References?

## Layout pitfalls (before to after)

1. **LazyColumn inside verticalScroll** (crash: infinite height)

```kotlin
// Before
Column(Modifier.verticalScroll(rememberScrollState())) { LazyColumn { items(list) { Row(it) } } }
// After: single scroller
LazyColumn { item { Header() }; items(list, key = { it.id }) { Row(it) } }
```

2. **fillMaxSize inside scroll**

```kotlin
// Before
Column(Modifier.verticalScroll(s)) { Box(Modifier.fillMaxSize()) { ... } }
// After
Column(Modifier.verticalScroll(s)) { Box(Modifier.fillMaxWidth().heightIn(min = 200.dp)) { ... } }
```

3. **Modifier order** (background/clickable/padding)

```kotlin
// Before: ripple clipped wrongly, padding outside background
Modifier.padding(16.dp).background(c).clickable { }
// After: clip, then clickable, then inner padding
Modifier.clip(shape).background(c).clickable(onClick = onClick).padding(16.dp)
```

4. **weight outside Row/Column scope**: `Modifier.weight(1f)` only works as a direct child of Row/Column; inside a `Box` or after a wrapper, use `fillMaxWidth()` or move the weight up.

5. **Fixed-height text container**

```kotlin
// Before
Button(onClick, Modifier.height(40.dp)) { Text(label) }
// After
Button(onClick, Modifier.heightIn(min = 48.dp)) { Text(label) }
```

6. **Text pushing siblings off-screen**

```kotlin
Row { Text(title, Modifier.weight(1f), maxLines = 1, overflow = TextOverflow.Ellipsis); Icon(...) }
```

7. **Nested Box soup**: collapse `Box { Box { Column } }` into one `Column` with `Modifier` padding/background.
