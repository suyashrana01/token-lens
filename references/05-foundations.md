# 5 — Spacing, sizing, shape, elevation, motion and layout

## Spacing (4px base)
`space.0, 025 (1), 050 (2), 100 (4), 150 (6), 200 (8), 300 (12), 400 (16), 500 (20), 600 (24), 800 (32), 1000 (40), 1200 (48), 1600 (64), 2000 (80), 2400 (96)`
- The number ÷ 100 = multiples of 4px: `space.400` = 4 × 4 = 16px. In Tailwind this lines up with the default scale (`p-4` = 16px).
- Same values on every platform: px (web, as rem), pt (iOS), dp (Android).
- Use small steps inside components (050–300) and larger steps between groups and sections (400–2400). Spacing inside a group must be visibly smaller than between groups.

## Sizing
- `size.icon.sm/md/lg/xl` = 16 / 20 / 24 / 32.
- `size.touch-target.web/ios/android` = 24 / 44 / 48. Web 24 is the WCAG 2.2 minimum (2.5.8); aim for 44 on touch-first web.
- `control.height.sm/md/lg` from density: compact 32/36/40 · comfortable 36/40/48 · spacious 40/48/56. On mobile, controls below 44pt/48dp need a larger invisible hit area.

## Radius
Scales by corner style (none, xs, sm, md, lg, xl, 2xl, full):
- sharp: 0, 1, 2, 4, 6, 8, 12 · soft: 0, 2, 4, 8, 12, 16, 24 · round/pill: 0, 4, 8, 12, 16, 24, 32; pill makes `button.radius` full.
- **Nested radius rule**: inner radius = outer radius − padding (a 16px card with 8px padding holds 8px-radius items).
- Platform feel: iOS uses continuous ("squircle") corners in system components; Material 3 uses a shape scale with fully rounded buttons. See `06-platforms.md`.

## Borders and focus
- `border.width.thin/thick` = 1 / 2.
- Focus ring: `border.focus.width` 2, `border.focus.offset` 2, colour `color.border.focus` (≥ 3:1). Use `:focus-visible` on the web so the ring shows for keyboard users without flashing on clicks.

## Elevation
- `shadow.raised / overlay / modal` per theme (dark values are stronger but less visible).
- Light theme: shadows show elevation. Dark theme: lighter surfaces show elevation (`bg.surface-raised`), shadows support it.
- Flat style: replace shadows with `border.subtle` outlines; keep `shadow.modal` for overlays.
- Material 3 uses tonal elevation (surface tint) and iOS uses materials/blur for bars and sheets; don't paint over native system bars with flat colours (`06-platforms.md`).

## Opacity
`opacity.disabled` 0.38, `opacity.hover-overlay` 0.08, `opacity.pressed-overlay` 0.12 (state layers, as in Material). Prefer dedicated colour tokens over opacity for text, so contrast stays checkable.

## Z-index
`z.base 0, dropdown 1000, sticky 1100, overlay 1200, modal 1300, popover 1400, toast 1500, tooltip 1600`. Never use arbitrary z-index values in components.

## Motion
- Durations: `instant 0, fast 100, base 200, slow 300, slower 500` ms.
- Easing: `standard (0.2, 0, 0, 1)`, `enter (0, 0, 0, 1)` — decelerate, `exit (0.3, 0, 1, 1)` — accelerate.
- Reduced motion: the CSS export sets durations to 0 under `prefers-reduced-motion`; native code should check the OS setting (`accessibilityReduceMotion`, `ANIMATOR_DURATION_SCALE`/`Settings.Global`).
- Platform feel: iOS favours spring animations; Android M3 uses its easing and duration tokens. Map `motion.*` to the closest native equivalent rather than forcing identical curves (`06-platforms.md`).
- Motion style knob: minimal (fast/base only, no decorative motion), standard, expressive (slower, springier, more choreography).

## Breakpoints and layout (web)
- `breakpoint.sm 640, md 768, lg 1024, xl 1280, 2xl 1536` (Tailwind-compatible).
- `layout.content-max` 1200, `layout.gutter` = `space.600`.
- Grid: 4 columns on small, 8 on medium, 12 on large screens is a sensible default; keep gutters on the spacing scale.
- Native apps use size classes (iOS) and window size classes (Android: compact < 600dp, medium 600–839, expanded ≥ 840) rather than web breakpoints.
