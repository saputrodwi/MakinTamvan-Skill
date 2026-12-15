# DESIGN.md

Project design record. Read before any UI work, update after design decisions. Keep it short.

## Brief

- App and audience:
- Mood (3 words):
- Modes: light / dark / both
- Dynamic color: yes / no
- Must keep (brand color, font, logo):

## Color

- Harmony: <complementary | analogous | triadic | split-complementary | tetradic>, because <reason>
- Dominant (about 60%): <name> `#hex`
- Supporting (about 30%): <name> `#hex`, <name> `#hex`
- Accent (about 10%): <name> `#hex`
- Semantic: success `#hex`, warning `#hex`, error `#hex`
- Contrast verified with scripts/contrast.py: yes / no (date)

## Typography

- Heading: <family>, weights: <...>
- Body: <family>, weights: <...>
- Source: bundled res/font

## Shape and spacing

- Radius scale: 4 / 8 / 12 / 16 / 24 dp (`Shape.kt`)
- Spacing grid: 4 / 8 dp tokens (`Spacing.kt`)
- Screen padding: 16 dp; touch target: 48 dp

## Icons

- Family and style: <Material outlined | custom 2dp stroke round>
- Custom icons live in: <path>

## Components

- Shared: <ScreenScaffold, SectionHeader, EmptyState, ...>
- Navigation: <bottom bar with N items | drawer | ...>

## Decisions log

- <date>: <decision and reason>

## Known gaps

- <things not verified or left for later>
