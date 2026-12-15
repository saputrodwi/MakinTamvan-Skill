# Compose Implementation (lightweight and idiomatic)

Match the project's existing Material version and conventions first. Never mix Material 2 and 3 in new code.

## Composable shape

```kotlin
@Composable
fun SectionHeader(
    title: String,
    modifier: Modifier = Modifier,     // first optional parameter
    actionLabel: String? = null,
    onActionClick: (() -> Unit)? = null,
) { /* stateless */ }
```

- Required params first, then `modifier: Modifier = Modifier`, then optional params, then trailing content lambda.
- Apply `modifier` to the root element only, once, as the first in the chain (`modifier.padding(...)`).
- Stateless by default: take state and callbacks (`value`, `onValueChange`). Hoist state to the lowest common parent, or to the ViewModel if it already exists.
- Do not pass ViewModels into reusable components; pass plain values and lambdas.

## State

- `remember { }` for UI-only state; `rememberSaveable { }` for state that must survive rotation and process death (text input, selected tab, scroll toggles).
- `derivedStateOf` for values computed from frequently changing state (e.g. `showFab by remember { derivedStateOf { listState.firstVisibleItemIndex > 0 } }`).
- `collectAsStateWithLifecycle()` only if `androidx.lifecycle:lifecycle-runtime-compose` is already a dependency; otherwise `collectAsState()`. Do not add dependencies.
- No side effects in the composition body. Use `LaunchedEffect(key)` for one-shot work, `DisposableEffect(key)` for register/unregister, `rememberCoroutineScope()` for event-driven launches. Keys must reflect real inputs.
- Do not store `Context`, `Activity`, or lambdas capturing them in `remember` without `rememberUpdatedState` and cleanup.

## Lists

```kotlin
LazyColumn(contentPadding = PaddingValues(Spacing.lg), verticalArrangement = Arrangement.spacedBy(Spacing.sm)) {
    items(items = list, key = { it.id }, contentType = { "row" }) { item ->
        ItemRow(item, onClick = { onItemClick(item.id) })
    }
}
```

- Always `key = { stable unique id }`. Never use index if items reorder.
- Never nest a `LazyColumn` in a vertically scrolling parent; use `item {}` blocks.
- Keep item composables cheap; no heavy work or object allocation per item.

## Avoid unnecessary recomposition

- Pass stable types (primitives, `String`, `@Immutable`/`@Stable` classes, immutable `List` wrappers if the project uses them).
- Hoist lambdas that capture changing state with `remember` only when profiling-level need; do not micro-optimize by default.
- Read state as late as possible (`Modifier.graphicsLayer { alpha = a }` instead of `Modifier.alpha(a)` for frequently animated values).

## Theme tokens

```kotlin
Text(title, style = MaterialTheme.typography.titleMedium, color = MaterialTheme.colorScheme.onSurface)
Surface(color = MaterialTheme.colorScheme.surfaceVariant, shape = MaterialTheme.shapes.medium) { }
Modifier.padding(Spacing.lg)
```

No `Color(0x...)`, no `fontSize = 17.sp`, no `16.dp` literals in screens; use tokens. A one-off literal is allowed only with a comment explaining why a token does not fit.

## Strings

Use `stringResource(R.string.x)`; add new strings to `res/values/strings.xml` (and match the project's other locale files if they exist). No emoji in strings. Use plurals for counts (`pluralStringResource`).

## Accessibility

- Meaningful icons: `contentDescription = stringResource(...)`. Decorative: `contentDescription = null`.
- Clickable rows: `Modifier.clickable(role = Role.Button, onClickLabel = ...)` or use `Modifier.semantics(mergeDescendants = true) { }` to merge children.
- Toggles/selectables: `Modifier.toggleable` / `selectable` with the right `Role`.
- State descriptions for custom controls via `Modifier.semantics { stateDescription = ... }`.
- Heading roles for titles: `Modifier.semantics { heading() }`.
- Touch target >= 48dp; contrast per `color-theory.md`.

## Previews

Add `@Preview` for new components (zero runtime cost). Use theme wrapper, small sample data defined in the preview only (not in production code). Include a dark preview via `uiMode = Configuration.UI_MODE_NIGHT_YES` and one with `fontScale = 1.3f` for text-heavy components.

```kotlin
@Preview(name = "Light") @Preview(name = "Dark", uiMode = Configuration.UI_MODE_NIGHT_YES)
@Composable private fun SectionHeaderPreview() { AppTheme { SectionHeader("Recent") } }
```

## Material 3 notes

- Experimental APIs (`TopAppBar`, `ModalBottomSheet`, `SearchBar`, etc. depending on version) need `@OptIn(ExperimentalMaterial3Api::class)` on the function or file. Check the BOM version before using newer APIs.
- Use `Scaffold`, `Surface`, `Card`, `FilledTonalButton`, `ListItem`, `NavigationBar` rather than custom reimplementations.
- Prefer `Modifier.minimumInteractiveComponentSize()` for small custom clickables.

## Do not

`!!`, `GlobalScope`, `runBlocking`/`Thread.sleep` on main, heavy work in composition, mutable state inside `object`/top-level `val`, hardcoded dispatchers in UI, logging user data.
