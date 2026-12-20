# 4 — Typography by platform

Same **role names** everywhere (`type.display`, `type.heading-1` … `type.caption`, `type.code`); each platform gets sizes and units from its own standard.

## Roles and default scales

| Role | Web (px → rem) | iOS (pt · Dynamic Type style) | Android (sp · Material 3 role) |
|---|---|---|---|
| display | 48/56 · fluid | 34/41 · Large Title | 36/44 · displaySmall |
| heading-1 | 36/44 · fluid | 28/34 · Title 1 | 32/40 · headlineLarge |
| heading-2 | 28/36 · fluid | 22/28 · Title 2 | 28/36 · headlineMedium |
| heading-3 | 22/30 | 20/25 · Title 3 | 24/32 · headlineSmall |
| title | 18/26 | 17/22 · Headline | 22/28 · titleLarge |
| body-large | 18/28 | 17/22 · Body | 16/24 · bodyLarge |
| body | 16/24 | 17/22 · Body | 14/20 · bodyMedium |
| body-small | 14/20 | 15/20 · Subheadline | 12/16 · bodySmall |
| label | 14/20 medium | 13/18 semibold · Footnote | 14/20 medium · labelLarge |
| caption | 12/16 | 12/16 · Caption 1 | 11/16 medium · labelSmall |
| code | 14/20 mono | 16/21 mono · Callout | 14/20 mono |

Sources: Apple HIG Dynamic Type sizes (default "Large" setting) and the Material 3 type scale. Values are size/line-height.

**Android body size**: Material uses 14sp (`bodyMedium`) for most body text and 16sp (`bodyLarge`) for longer reading and inputs. For reading-heavy apps, map `type.body` to `bodyLarge` in the platform file.

## Web rules
- **rem units, 16px base.** Never set `html { font-size: 62.5% }` hacks; respect the user's browser setting.
- **Body and input text ≥ 16px on mobile web.** iOS Safari zooms into inputs with smaller text.
- **Fluid headings**: `display`, `heading-1`, `heading-2` use `clamp()` between 375px and 1280px viewports (min ≈ 75–86% of max). Body text stays fixed.
- Line length: constrain running text to ~45–75 characters (`max-width: 65ch` on prose).
- Tabular figures (`font-variant-numeric: tabular-nums`) for tables and changing numbers.
- Font loading: `font-display: swap` and a fallback stack with similar metrics, to limit layout shift.

## iOS rules
- Default to the **system font (SF Pro)** unless the brand font is licensed for apps.
- **Support Dynamic Type**: the SwiftUI export uses text styles (`.system(.body)`) or `Font.custom(_:size:relativeTo:)` for custom fonts, so text scales with the user's setting, including the accessibility sizes.
- Test layouts at the largest accessibility sizes: allow wrapping, stack horizontal layouts vertically when text grows.
- Letter spacing (tracking) follows Apple's defaults per size; the system font applies it automatically.

## Android rules
- Default to **Roboto / the system font**, or the brand font loaded through `res/font`.
- Use **sp** for text so it respects the user's font scale (up to 200% on recent Android versions); use dp for everything else.
- Avoid fixed-height containers around text; test at 200% font scale.
- Material 3 roles map onto `MaterialTheme.typography`, so standard components pick up the scale automatically.

## Composite tokens
Each `type.*` token bundles fontFamily, fontSize, fontWeight, lineHeight (unitless ratio) and letterSpacing. Never set these separately in components; use the composite.

## Customising
- Brand font with a larger x-height may need sizes ~1px smaller; very condensed fonts may need larger. Adjust in the platform file, then re-validate.
- If the client wants an identical scale across platforms (unified strategy), use the web scale in px for all three — but keep Dynamic Type / font scaling support, and keep body ≥ 16 on mobile.
- Type scale ratio: the defaults follow platform standards rather than a strict mathematical ratio. If a client wants a ratio (e.g. 1.25), generate it for web headings only; platform scales should stay close to native.
