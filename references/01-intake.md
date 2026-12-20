# 1 — Intake and the System brief

Every client is different. The intake turns their requirements into a short **System brief** that drives the config, the platform strategy, the exports and the components.

## Questions (ask only what you can't infer)

**Brand**
- Primary colour (hex). Secondary or accent colours? Is there a brand guide?
- Must the exact brand colour appear on primary buttons, or only somewhere recognisable?
- White or dark text on the brand colour, if the client has a preference?
- Fonts: brand typeface for headings and body? Licensed for web and apps? Fallback to platform fonts on mobile?

**Products and platforms**
- Which surfaces: marketing site, web app, iOS app, Android app, tablet, desktop, embedded/kiosk?
- How are the apps built: native (SwiftUI/UIKit, Compose/Views), React Native, Flutter, web views?
- Platform strategy: should iOS and Android look the same as each other and the web, or feel native? (`06-platforms.md`)

**Stack**
- Web framework and UI library with versions (Tailwind v3 or v4? shadcn/ui? MUI v5 or v6+? Chakra? Ant Design? plain CSS?).
- Is there an existing component library or token file to keep compatible with?
- Monorepo / package delivery? (npm package, Swift package, Gradle module)

**Themes and variants**
- Light and dark? High-contrast theme? Follow the system setting by default?
- Multiple brands or white-label clients from one system?
- Density modes (compact for data-heavy screens)?

**Style**
- Corner style: sharp / soft / round / pill.
- Elevation: flat (borders), subtle shadows, pronounced shadows.
- Motion: minimal / standard / expressive.
- Overall feel in three adjectives (e.g. "calm, precise, trustworthy").

**Accessibility and compliance**
- WCAG 2.2 AA (default) or AAA? Any legal requirement (e.g. public sector, the European Accessibility Act)?

**Deliverables**
- Figma variables? Which Figma plan (it limits modes per collection)?
- Code outputs for which platforms? Component library? Docs site?

## Defaults when unanswered
Hybrid strategy · light + dark following the system setting · WCAG 2.2 AA · soft corners · comfortable density · subtle elevation · standard motion · platform system fonts on mobile, brand font or Inter on web · outputs: tokens, CSS, docs, plus whatever the detected stack needs.

## System brief (write this, confirm when the work is large)

```
System brief — <client / product>
Brand: primary #XXXXXX (exact on buttons: yes/no) · secondary … · on-brand text: auto/light/dark
Fonts: web <family> · iOS <family/system> · Android <family/system>
Platforms: web (<framework>, <library vX>) · iOS (<SwiftUI/RN/Flutter>) · Android (<Compose/RN/Flutter>)
Strategy: native / unified / hybrid — <one line on what's shared and what's native>
Themes: light, dark [, high-contrast] · default: follow system
Style: corners <style> · density <density> · elevation <style> · motion <style>
Accessibility: WCAG 2.2 <AA/AAA>
Deliverables: tokens (DTCG) · <exports> · Figma variables <yes/no> · docs · components: <list>
Assumptions: <anything assumed>
```

## Config fields (scripts/generate.py)

| Field | Values | Default | Effect |
|---|---|---|---|
| `name` | text | — | Used in docs and manifest |
| `brand.primary` | hex | required | Anchors the brand ramp; exact value kept at its nearest step |
| `brand.secondary` | hex or null | null | Adds a secondary ramp |
| `on_accent` | `auto` / `light` / `dark` | auto | Text colour on primary buttons. `auto` keeps the exact brand colour if either white or dark text passes; `light` forces white text (darkens the button fill if needed) |
| `neutral_tint` | true / false | true | Tints greys slightly towards the brand hue |
| `accessibility` | `AA` / `AAA` | AA | Text contrast 4.5:1 or 7:1 |
| `platforms` | list of web/ios/android | all three | Typography files generated |
| `fonts.<platform>.sans/mono` | text or list | platform defaults | Font families |
| `radius_style` | sharp / soft / round / pill | soft | Radius scale; pill makes buttons fully rounded |
| `density` | compact / comfortable / spacious | comfortable | Control heights (32–40 / 36–48 / 40–56) |
