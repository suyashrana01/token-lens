# 3 — Colour, themes and WCAG

## 1. Ramps in OKLCH
- Ramps are generated in **OKLCH**, where equal lightness steps look equal and hue stays stable (HSL ramps drift and go muddy).
- Steps: 50, 100, 200 … 900, 950. Lightness is fixed per step across all hues, so `blue.600` and `red.600` have similar contrast — this makes semantic mapping predictable.
- Chroma tapers towards the light and dark ends and is clamped to the sRGB gamut.
- The **exact brand colour is anchored** at its nearest step; the rest of the ramp is built around it.
- Neutrals: a finer ramp (0–975) with a slight brand-hue tint (`neutral_tint`), so greys feel related to the brand. Turn the tint off for strictly neutral greys.
- Status ramps: green (success), amber (warning), red (error), blue (info). If the brand hue sits close to a status hue (e.g. a red brand), make sure errors stay distinguishable from brand accents — use icons and text, and consider a different hue for one of them.

## 2. Semantic mapping per theme
Light and dark are mapped separately — dark mode is designed, not inverted.

| Role | Light | Dark |
|---|---|---|
| Canvas / surface / raised | near-white canvas, white surfaces | dark grey (≈ L 0.18–0.24), **never pure black** |
| Elevation | shadows | lighter surfaces (+ stronger, subtler shadows) |
| Text primary / secondary / tertiary | near-black / mid-dark grey / mid grey | near-white / light grey / mid-light grey |
| Primary action | the brand step that carries readable text | a lighter brand step, usually with dark text |
| Status text | 700 step | 300 step |
| Status tinted background | 50 step | 900 step |

The generator starts from these preferred steps and **moves along the ramp until each required contrast passes**, logging every move in `report.md`.

## 3. Contrast requirements checked (WCAG 2.2)

| Pair | Minimum (AA) | AAA |
|---|---|---|
| All text tokens on canvas, surface, raised, sunken | 4.5:1 | 7:1 |
| `text.on-accent` on primary (default, hover, pressed) | 4.5:1 | 7:1 |
| `text.inverse` on `bg.inverse`; text on secondary actions | 4.5:1 | 7:1 |
| Status text on surface and on its subtle background; on-solid on solid | 4.5:1 | 7:1 |
| `border.default`, `border.strong`, `border.focus`, icons on canvas and surface | 3:1 (1.4.11) | 3:1 |
| `action.primary` against the surface | advisory 3:1 | advisory |

Large text (≥ 24px, or ≥ 18.66px bold) only needs 3:1, but the system uses 4.5:1 for all text tokens because a token can't know the size it will be used at.

The advisory check: a filled button identified by its label doesn't strictly need 3:1 against the page, but a very light brand fill (e.g. yellow on white) makes the button's shape hard to see. When this warns, add a `border.default` outline to primary buttons or use the brand on a darker surface.

## 4. Dark-mode specifics
- Surfaces get **lighter** as they rise (canvas < surface < raised); sunken goes darker.
- Reduce saturation of large coloured areas; vivid colours glow on dark backgrounds.
- Avoid pure white (#FFF) body text on near-black where it causes halation; `text.primary` is a near-white neutral.
- Re-check every status colour — reds and greens that pass on white often fail on dark grey.
- Shadows are still used (stronger opacity) but carry less meaning; borders (`border.subtle`) help separate surfaces.
- Images and illustrations may need dark variants or a reduced-brightness treatment.

## 5. When the brand colour fails — client options
The report flags it. Present the options in plain words:

1. **Keep the exact brand on buttons with dark text** (`on_accent: auto` does this when dark text passes) — common for yellow, orange, light green brands.
2. **White text on a darker brand step** (`on_accent: light`) — the button is slightly darker than the logo colour; the exact brand stays as `brand.accent` for large areas, illustrations, the logo.
3. **Brand as accent only** — buttons use a neutral or a darker brand step; brand appears in highlights and imagery.

Never pick silently; never pass a failing pair. If a client accepts a failing pair (e.g. legacy brand rules), record it as an exception with the ratio and where it's allowed (large text only, logos).

## 6. Colour-vision deficiency
- Status colours must never be the only signal — pair with icons and text (WCAG 1.4.1).
- Check success vs error under deuteranopia/protanopia; the amber/red pair under tritanopia.
- Data-viz palettes: the generator gives 8 hues that meet 3:1 against the surface in each theme. Pair series with labels, markers or patterns; for more than ~6 series, use direct labels or small multiples.

## 7. High-contrast theme (optional)
Copy the dark or light semantic file to `semantic.high-contrast.json`, push text to `neutral.0/975` extremes, borders to `border.strong` everywhere, and validate with `--aaa`. Respect `prefers-contrast: more` on the web and "Increase Contrast" on iOS.

## 8. APCA (optional, advisory)
APCA is the contrast method proposed for WCAG 3. It's not a requirement yet. If a client asks, report APCA Lc values as extra information alongside the WCAG 2.2 ratios, never instead of them.
