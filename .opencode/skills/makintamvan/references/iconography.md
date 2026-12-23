# Iconography

## Hard rules

- **No emoji or emoji-like characters anywhere**: UI text, strings, code, comments, resource files. No text glyphs used as icons (no arrows, check marks, stars typed as characters).
- Every icon has meaning. Icon-only buttons need a `contentDescription` (and a tooltip/label where meaning is unclear).
- Pick **one family and style** per app (outlined, filled, or rounded). Do not mix. Selected state may swap outlined to filled within the same family. Menu and navigation icons must be drawn as a batch under the **Icon-set contract** below; `audit.py` flags mixed stroke weights in one file.
- Sizes: 24dp default, 20dp dense, 18dp inside chips; touch target stays 48dp.

## Sources, in order of preference

1. **Material core icons** (`androidx.compose.material.icons.Icons.Default/Outlined/Rounded`): zero new dependency. Core set is small (Add, Close, Search, Settings, Home, Menu, Delete, Edit, Check, ArrowBack, Favorite, Share, ...). Do NOT add `material-icons-extended`.
2. **Custom vector** (author SVG, convert by hand) when the core set lacks the glyph or the theme needs a distinct style.
3. Existing project drawables: reuse before creating new.

## Authoring custom icons

- 24 x 24 viewport. Keep 2dp padding inside (live area 20x20).
- Stroke style: 2dp stroke, round caps, round joins, no fill (outlined) OR solid fill (filled). Same weight as the rest of the set.
- Align to the pixel grid (even coordinates, 0.5 offsets only for odd stroke widths), balance optically (circles slightly larger than squares).
- Single color; tint at use site. No gradients in UI icons.

### SVG to Vector Drawable by hand

SVG: `<path d="M12 5v14M5 12h14" stroke="#000" stroke-width="2" stroke-linecap="round" fill="none"/>`

Vector Drawable (`res/drawable/ic_plus.xml`):

```xml
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp"
    android:viewportWidth="24" android:viewportHeight="24">
    <path
        android:pathData="M12,5v14M5,12h14"
        android:strokeColor="#FF000000"
        android:strokeWidth="2"
        android:strokeLineCap="round"
        android:strokeLineJoin="round"/>
</vector>
```

Rules: `d` goes to `android:pathData` (commas allowed); `stroke` to `strokeColor`, `stroke-width` to `strokeWidth`, `stroke-linecap` to `strokeLineCap`, `fill` to `fillColor` (omit for none). Use `android:tint="?attr/colorControlNormal"` on the `<vector>` for XML usage, or tint in Compose (below). No `<g transform>` mistakes: apply transforms by editing coordinates.

### SVG to ImageVector (Kotlin, no tooling)

```kotlin
val IconPlus: ImageVector by lazy {
    ImageVector.Builder(
        name = "Plus", defaultWidth = 24.dp, defaultHeight = 24.dp,
        viewportWidth = 24f, viewportHeight = 24f,
    ).addPath(
        pathData = PathData {
            moveTo(12f, 5f); verticalLineToRelative(14f)
            moveTo(5f, 12f); horizontalLineToRelative(14f)
        },
        stroke = SolidColor(Color.Black), strokeLineWidth = 2f,
        strokeLineCap = StrokeCap.Round, strokeLineJoin = StrokeJoin.Round,
    ).build()
}
```

Imports: `androidx.compose.ui.graphics.vector.ImageVector`, `...vector.PathData` (use `addPath(pathData = PathData { ... })` or `path { }` builder DSL), `androidx.compose.ui.graphics.SolidColor`, `StrokeCap`, `StrokeJoin`. Check the project's Compose version for the exact builder API (`path(...) { }` DSL is the most stable). The color in the vector is ignored when you tint it.

Command mapping: `M/m` moveTo/moveToRelative, `L/l` lineTo, `H/h` horizontalLine, `V/v` verticalLine, `C/c` curveTo, `A/a` arcTo, `Z` close.

## Icon-set contract (menu / navigation icons)

Slopped icon sets come from improvising icons one at a time. The contract:

1. **Inventory before drawing.** List every slot (bottom nav, side menu, FAB, row icons) with its meaning in one table. Material core glyphs win (`Icons.Default/Outlined/Rounded`); custom paths only when the glyph genuinely does not exist.
2. **One grammar for the whole set.** Same family, same stroke weight (2dp on the 24dp grid), same caps/joins (round/round), same corner style, same visual density (3 or fewer path primitives per icon), same live area. Menu icons that look like they came from five different sources are the classic AI-slop tell.
3. **Draw the set in one pass, in one file** (`ui/icons/AppIcons.kt`), before wiring the UI, so every icon is a sibling of the others, not an afterthought. `audit.py` flags mixed stroke weights inside one file (`mixed-stroke-width`).
4. **Theme shows up in the tint, not in the shape.** A neon theme keeps the same clean outlines and gets a different `colorScheme` tint; never redraw icons with per-icon "themed" flourishes.
5. **No gradients on icons.** Tint is a single color from `MaterialTheme.colorScheme` (`audit.py` flags `tint = Brush.*` as an error).

## Anti-slop self-check for every custom path

Answer all of these before shipping a `pathData`; if any is no, fall back to the nearest Material core glyph instead of improvising:

- [ ] 3 or fewer path primitives?
- [ ] Silhouette still reads when shrunk to 18dp in your head?
- [ ] Not an emoji/clip-art silhouette (flames, leaves, sparkles, waves, smiles, rooftops)?
- [ ] Not the stock look of a free icon set (familiar, unowned)?
- [ ] One clear object, no mixed metaphors (half arrow, half cloud)?
- [ ] No detail strokes under 1.5dp and no inner texture lines?
- [ ] Visually matches its siblings in roundness and density?

## Tinting

```kotlin
Icon(
    imageVector = IconPlus,                       // or painterResource(R.drawable.ic_plus)
    contentDescription = stringResource(R.string.add),
    tint = LocalContentColor.current,              // follows the parent's content color
)
```

Default `tint` of `Icon` is already `LocalContentColor.current`. Set `tint = Color.Unspecified` only to keep multicolor art. Never hardcode a tint color; use `MaterialTheme.colorScheme.*`.

## Example custom icons (24dp, 2dp stroke, round caps/joins)

```
Plus:    M12,5v14 M5,12h14
Check:   M5,12.5l4.5,4.5L19,7.5
Arrow:   M5,12h14 M13,6l6,6l-6,6
Search:  M10.5,4a6.5,6.5 0 1,0 0,13a6.5,6.5 0 1,0 0,-13 M15.5,15.5L20,20
```

All use `strokeWidth=2`, `strokeLineCap=round`, `strokeLineJoin=round`, no fill. Put new icons in one file (`ui/icons/AppIcons.kt`) or `res/drawable/ic_*.xml`; follow the project's existing choice.

## Accessibility

- `contentDescription = stringResource(...)` for meaningful icons; `null` if the neighboring text already says it (decorative).
- Do not rely on color alone; pair status colors with an icon or text.

## Launcher and brand logo

- Use an **adaptive icon**: `res/mipmap-anydpi-v26/ic_launcher.xml` with `<background>` (solid color drawable or vector), `<foreground>` (vector), `<monochrome>` (for themed icons on Android 13+). Foreground artwork must fit the 66dp safe zone of a 108dp canvas.
- Vector only (no big PNGs). Simple geometric mark, one or two colors from the palette. Text in logos is a poor idea at small sizes.
- Do not overwrite the existing launcher icon unless asked.
