# Color Theory and Palette Rules

## Color Wheel Harmonies & Proportion Rule

- **Complementary:** Two opposite colors on the wheel (e.g., red + green). Creates high contrast and mutual visual emphasis.
- **Analogous:** Adjacent colors on the wheel (e.g., blue-green, green, yellow-green). Creates cohesive, harmonious transitions.
- **Triadic:** Three evenly spaced colors forming an equilateral triangle (e.g., green, purple, orange). Balances vibrancy and contrast.
- **Split-Complementary:** One base color paired with the two colors adjacent to its direct opposite (e.g., green + red-violet + red-orange). Delivers strong contrast with less visual tension than direct complementary.
- **Tetradic (Rectangle):** Four colors forming a rectangle, consisting of two complementary pairs (e.g., red/green + orange/blue).
- **Proportion Rule:** Select a palette using the patterns above, then assign **one dominant color** for the largest surface area, using the remaining colors strictly as supporting tones and accents.

---

## Practical rules

1. **State your choice in writing**: which harmony, why it fits the app mood, the ONE dominant color, the supporting tones, the accent(s). Put it in `DESIGN.md`.
2. **Surface proportion**: about 60% dominant (backgrounds, large surfaces, tonal containers), 30% secondary (cards, bars, chips), 10% accent (primary action, highlights).
3. **Do not default to purple, blue, or green.** Derive the hue from the app's mood and content. If the project already has brand colors, keep them as dominant.
4. **Neutrals carry the UI.** Tint surfaces and outlines slightly toward the dominant hue (low chroma) instead of pure grey.
5. **Never hardcode colors in composables.** Use `MaterialTheme.colorScheme.*` or a small token object via `CompositionLocal` (for semantic extras like success or warning).
6. **No random gradients or glows.** A gradient needs a purpose (one hero surface at most) and must stay within the palette. **Never eyeball gradient hex values: compute the stops with the Gradient recipe below and verify with `scripts/gradcheck.py`.**

## Gradient recipe (deterministic, not eyeballed)

A gradient is allowed for **at most one hero surface per screen** (app header, empty-state backdrop, login screen). Everything else is a single tonal surface.

**How to compute the stops (2 stops; a third only as a middle tone of the same pair):**

1. **Base stop = an existing palette token** (`Color.kt` / `ColorScheme` role), never a fresh hex invented for the gradient.
2. **Second stop = base with exactly one knob turned:**
   - *Lighter/darker:* lightness step **10-40 points** (HSL L). Under 10 is invisible; over 40 bands. Light theme: step up 15-25; dark theme: step up only 8-15 and drop chroma.
   - *Slightly shifted:* hue shift **<= 30 degrees** in one direction (analogous). Never toward complementary (blue->orange in one gradient is rainbow slop).
   - *Desaturated:* saturation **down 10-20 points** for depth (reads as "farther"), keep lightness within 10 points.
3. **Keep hue within 30 degrees, saturation within 20 points, lightness step 10-40** between every adjacent pair of stops.
4. **No pure `#000000` / `#FFFFFF` stops** (off-tones only); in dark themes never step toward pure white.
5. **Direction and shape:** `Brush.linearGradient` at 90 degrees or 135 degrees across the hero; no multi-angle sweeps, no `radialGradient` glows, no animated color washes, no gradient under long text blocks.
6. **Text on the gradient must clear 4.5:1 on the worst stop** (lightest for dark text, darkest for light text). Check both stop colors with `scripts/contrast.py`; if it fails, add a solid scrim or move the text to a tonal container - do not "fix" it by brightening a stop into a band.
7. **Verify before shipping:**

```
python3 scripts/gradcheck.py "#0B6E4F" "#1FB88F"
```

`gradcheck.py` prints each stop's HSL, the deltas between adjacent stops, the pass/fail verdict, and text contrast against the lightest and darkest stop. Non-zero exit means the stops need recomputing.

**Slop tells (fix on sight):** purple/pink default hero gradient on an unrelated app, more than 2-3 stops, hue crossing halfway around the wheel, glow blobs, gradient on cards or every section, gradient used to hide a bad solid color.

## Mapping onto Material 3 `ColorScheme`

| Role | Use it for | Typical source |
|---|---|---|
| primary / onPrimary | Main action, key controls | Accent or dominant (strong tone) |
| primaryContainer / onPrimaryContainer | Tonal emphasis surfaces, selected states | Dominant, light tint (dark: deep shade) |
| secondary / onSecondary | Secondary controls, filters | Supporting tone |
| secondaryContainer / onSecondaryContainer | Chips, nav indicator | Supporting, light tint |
| tertiary / onTertiary (+ container) | Small contrast accents | Accent from harmony |
| background / onBackground | Screen canvas | Dominant neutral tint |
| surface / onSurface | Cards, sheets, bars | Same family as background, slightly shifted |
| surfaceVariant / onSurfaceVariant | Inputs, subtle containers, secondary text | Neutral with dominant tint |
| outline / outlineVariant | Borders, dividers | Mid neutral, check 3:1 for essential borders |
| error / onError (+ container) | Errors only | Red that stays distinct from dominant |

Prefer `surfaceContainer*` roles for layered tonal surfaces if the project's Material 3 version has them; otherwise use `surface` + `surfaceVariant`.

## Light and dark

- Build both schemes by hand. Dark is NOT an inversion.
- Dark: lower chroma, lighter accents (primary around tone 80), surfaces around tone 6 to 12 (not pure `#000000` unless the theme is AMOLED).
- Avoid pure `#FFFFFF` text on dark; use an off-white around tone 90.
- Re-check contrast for every pair in both schemes.

## Contrast (WCAG)

- Body text >= 4.5:1. Large text (>= 18sp, or >= 14sp bold) and icons/essential borders >= 3:1.
- Use `scripts/contrast.py`:

```
python3 scripts/contrast.py "#FFFFFF" "#1B5E20"
python3 scripts/contrast.py --scheme pairs.txt
```

`pairs.txt` (one pair per line, `name=foreground/background`, `#` starts a comment):

```
onPrimary=#FFFFFF/#0B6E4F
onSurface=#1A1C1A/#F6FBF6
onSurfaceVariant=#404943/#F6FBF6
outline=#707972/#F6FBF6
```

## Semantic colors

- Success, warning, error, info must differ from each other by hue AND lightness (do not rely on hue alone; pair with icon or label).
- Keep them away from the dominant hue (a green app needs a distinct success color, e.g. use a teal-leaning or add an icon).
- Expose extras through a token object:

```kotlin
@Immutable
data class ExtraColors(val success: Color, val onSuccess: Color, val warning: Color, val onWarning: Color)

val LocalExtraColors = staticCompositionLocalOf<ExtraColors> { error("ExtraColors not provided") }
```

## Example palettes (start points; verify contrast, then adjust)

| Mood | Harmony | Dominant | Supporting | Accent |
|---|---|---|---|---|
| Music player | Split-complementary | Deep indigo-violet `#2B2A4C` | Warm grey `#B6A6CA`, dusk `#3C3A63` | Coral `#FF8A65` |
| Finance | Analogous | Pine green `#0B6E4F` | Sea teal `#0F8B8D`, mint tint `#DCEFE6` | Amber `#E8A33D` |
| Notes | Complementary (muted) | Warm paper `#F7F3EA` | Ink `#2E2A26`, stone `#CFC8B8` | Rust `#B5532F` |
| Health | Analogous | Soft teal `#2A9D8F` | Pale aqua `#D6F0EC`, slate `#264653` | Sun yellow `#F2C14E` |
| Game | Triadic | Night navy `#14213D` | Electric orange `#FCA311`, steel `#3A506B` | Lime `#B8E04A` |
| Reading | Analogous | Sepia `#F3EBDD` | Cocoa `#5B4636`, olive `#7A7A4A` | Oxblood `#8C2F39` |
| Tools / utility | Tetradic (low chroma) | Graphite `#23272F` | Cool grey `#8B95A5`, slate blue `#4A6FA5` | Signal orange `#F28C28`, teal `#2EC4B6` |
| Creative / photo | Split-complementary | Warm charcoal `#1F1D1B` | Sand `#D9C8B0`, clay `#A3573C` | Cyan `#3CC7D9` |

These are seeds: run the pairs through `contrast.py` before using them as text/background.

## Compose wiring

```kotlin
private val LightColors = lightColorScheme(
    primary = Color(0xFF0B6E4F), onPrimary = Color(0xFFFFFFFF),
    /* ... all roles ... */
)
```

Raw `Color(0x...)` is allowed ONLY in `Color.kt` and `Theme.kt`. Everything else reads from `MaterialTheme.colorScheme`. See `assets/templates/Color.kt` and `Theme.kt`.
