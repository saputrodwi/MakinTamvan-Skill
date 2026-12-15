# Typography

## Rules

- Max **2 families**: one display/heading + one body, or just one family. Max **3 to 4 weights** total (e.g. Regular, Medium, SemiBold, optional Bold).
- Sizes in `sp` only. Never use `dp` for text. Layouts must survive font scale 1.3x (see checks below).
- Bundle only the weights actually used to keep the APK small. Prefer variable-free static `.ttf` per weight.
- Fonts match the theme mood. If the project already has fonts, keep them unless the user asks otherwise.

## Mood to font (all free, Google Fonts / OFL)

| Mood | Heading | Body | Notes |
|---|---|---|---|
| Techy / futuristic | Space Grotesk | Inter | Geometric, crisp numerals |
| Calm / minimal | DM Sans | DM Sans (single family) | Soft, neutral |
| Playful / friendly | Fredoka or Nunito | Nunito | Rounded; keep weights few |
| Editorial / reading | Lora or Source Serif 4 | Source Sans 3 | Serif heading, humanist body |
| Luxury / elegant | Playfair Display | Jost | Use heading sparingly, large sizes only |
| Retro / game | Press Start 2P (labels only) or Chakra Petch | Inter | Pixel fonts only for short labels, never body |
| Utility / tool | Roboto Flex or Inter | Inter | Safe, dense UI |
| **Safe default** | Inter | Inter | Single family, excellent legibility |

Check each font's license (OFL/Apache is fine to bundle) and that it covers the languages the app needs (Latin Extended etc.).

## Bundled vs downloadable

| Option | Pros | Cons |
|---|---|---|
| **Bundled** `res/font/*.ttf` | Works offline, deterministic, no extra dependency | Adds APK size (about 100 to 300 KB per weight) |
| Downloadable Google Fonts provider | Zero APK cost | Needs `androidx.compose.ui:ui-text-google-fonts` dependency, `res/values/font_certs.xml`, Google Play Services on device, first-use delay, fallback needed |

**Recommendation for this setup: bundled.** It needs no new dependency (never add one without asking), works without Play Services, and behaves identically in CI-built APKs. Use downloadable only if the user asks and the dependency already exists.

File naming: lowercase, digits, underscores only, e.g. `inter_regular.ttf`, `inter_medium.ttf`, `inter_semibold.ttf`.

## Material 3 scale mapping

Guideline values (sp / line height sp / letter spacing sp). Adjust per font; keep line height about 1.3 to 1.5x size for body, tighter for display.

| Style | Use | Size | Line | Tracking | Weight |
|---|---|---|---|---|---|
| displayLarge | Hero numbers only | 57 | 64 | -0.25 | Regular |
| displayMedium | Rare | 45 | 52 | 0 | Regular |
| displaySmall | Rare | 36 | 44 | 0 | Regular |
| headlineLarge | Screen title (large) | 32 | 40 | 0 | SemiBold |
| headlineMedium | Section hero | 28 | 36 | 0 | SemiBold |
| headlineSmall | Dialog/section title | 24 | 32 | 0 | SemiBold |
| titleLarge | Top app bar title | 22 | 28 | 0 | Medium |
| titleMedium | List item title, card title | 16 | 24 | 0.15 | Medium |
| titleSmall | Small titles | 14 | 20 | 0.1 | Medium |
| bodyLarge | Main body | 16 | 24 | 0.5 | Regular |
| bodyMedium | Secondary body | 14 | 20 | 0.25 | Regular |
| bodySmall | Captions | 12 | 16 | 0.4 | Regular |
| labelLarge | Buttons | 14 | 20 | 0.1 | Medium |
| labelMedium | Chips, tabs | 12 | 16 | 0.5 | Medium |
| labelSmall | Tiny labels (avoid below 11) | 11 | 16 | 0.5 | Medium |

Letter spacing: slightly negative on large display, slightly positive on small caps/labels. Never track body text tightly.

## Kotlin template (`Type.kt`)

See `assets/templates/Type.kt` for the full file. Core pattern:

```kotlin
val AppFont = FontFamily(
    Font(R.font.inter_regular, FontWeight.Normal),
    Font(R.font.inter_medium, FontWeight.Medium),
    Font(R.font.inter_semibold, FontWeight.SemiBold),
)

val AppTypography = Typography(
    bodyLarge = TextStyle(
        fontFamily = AppFont, fontWeight = FontWeight.Normal,
        fontSize = 16.sp, lineHeight = 24.sp, letterSpacing = 0.5.sp,
    ),
    // ... remaining styles
)
```

Two families: define `HeadingFont` and `BodyFont`, apply heading to display/headline/title, body to body/label.

## Font scale checks (static)

- Never fix the height of containers holding text; use `heightIn(min = ...)`.
- Use `maxLines` + `overflow = TextOverflow.Ellipsis` for single-line titles, and let multi-line text wrap.
- Buttons and chips: allow wrap or `minHeight`, never `height(40.dp)` with text inside.
- In rows: use `Modifier.weight(1f)` on text so it shrinks instead of pushing siblings off-screen.
- Mentally test 360x640dp at 1.3x: nothing clipped, nothing overlapping, primary action still visible.
- Do not set `fontSize` ad hoc in composables; use `MaterialTheme.typography.*` (`.copy(...)` only for a documented exception).
