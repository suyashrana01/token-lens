# 7 — Components from tokens, in the client's library

Components are built **in the client's chosen library** (`references/libraries/`), using its own API and conventions, and consuming only semantic and component tokens.

## 1. Inventory (pick what the product needs)

| Group | Components |
|---|---|
| Actions | Button (primary, secondary, ghost, destructive, link; sizes sm/md/lg; icon button), button group, FAB (Android) |
| Inputs | Text field (label, help, error, prefix/suffix), textarea, select, combobox/autocomplete, checkbox, radio, switch, slider, date picker, file upload, OTP/PIN, search |
| Feedback | Alert/banner, toast/snackbar, badge, tooltip, progress (linear, circular), skeleton, spinner, empty state |
| Overlays | Dialog/modal, sheet/drawer (bottom sheet on mobile), popover, dropdown menu, context menu |
| Navigation | Tabs, segmented control, breadcrumbs, pagination, sidebar, top app bar / navigation bar, tab bar / navigation bar (mobile), stepper |
| Data | Card, list and list item, table (sortable header, row states, sticky header), avatar, tag/chip, stat/KPI, chart container |
| Layout | Stack, grid, divider, section header, container |

Start with the **foundation set**: button, text field, checkbox, radio, switch, select, dialog, toast, badge, card, tabs. Most other components are built from these.

## 2. Spec for every component
```
Component: <name>
Purpose: one line
Anatomy: container · label · icon · …
Variants: primary | secondary | … (each mapped to tokens)
Sizes: sm | md | lg → control.height.*, space.*, type.*
States: default · hover · pressed · focus-visible · disabled · loading · selected · error (as applicable)
Tokens: part → token (e.g. bg → button.primary.bg.default; label → type.label; radius → button.radius)
Accessibility: role · accessible name · keyboard (Tab, Enter/Space, Esc, arrows) · focus management · announcements
Platform notes: iOS / Android / web differences per the strategy
Content: label rules, max length, truncation
Do / don't: 2–3 each
```

## 3. State rules
- **Hover** (pointer only) and **pressed** use dedicated tokens (`-hover`, `-pressed`) or a state layer (`opacity.hover-overlay` / `pressed-overlay`) over the fill — pick one approach for the whole system.
- **Focus** uses `:focus-visible` (web) with `border.focus` at `border.focus.width` and `offset`; never remove focus outlines.
- **Disabled** uses `bg.disabled` / `text.disabled` (exempt from contrast) and keeps the component readable; prefer explaining *why* it's disabled.
- **Loading** keeps the component's size (no layout shift), shows progress, and blocks double submission.
- **Error** uses `status.error` for text and `input.border.error` for boundaries, plus an icon and message — never colour alone.
- **Selected** uses `action.primary-subtle` + `action.on-primary-subtle`, or a check/indicator.

## 4. Accessibility minimums (every component)
- Correct semantics (button vs link; native form controls or full ARIA patterns per the WAI-ARIA Authoring Practices).
- Visible label for every input; accessible names for icon-only buttons.
- Keyboard: everything reachable and operable; dialogs trap focus and return it on close; Esc closes overlays.
- Touch targets: 44pt (iOS), 48dp (Android), ≥ 24px (web, aim for 44 on touch).
- Text scaling: layouts survive 200% text (web zoom, Dynamic Type, font scale).
- Reduced motion respected in transitions.

## 5. Building with libraries — patterns
- **Headless/copy-in libraries (shadcn/ui, Radix, React Aria)**: keep their accessibility behaviour; style with token utilities; define variants with the library's pattern (e.g. `cva`).
- **Themed libraries (MUI, Chakra, Ant Design, Vuetify, Bootstrap)**: put tokens into the library theme first; then customise components through the theme (`components.MuiButton.styleOverrides`, Chakra recipes, Ant Design component tokens) rather than one-off CSS.
- **Native (SwiftUI, Compose)**: wrap system components with the theme (ButtonStyle in SwiftUI; MaterialTheme + custom composables in Compose); keep system behaviours (Dynamic Type, accessibility traits, ripple/state layers).
- **Never** hardcode a hex, px or font size in a component; if a needed token is missing, add it to the tokens and re-export.

## 6. Client-specific requirements
When a client's component spec differs from defaults (e.g. square buttons, uppercase labels, outlined inputs, denser tables):
1. Capture it in the System brief.
2. Express it as component tokens (`button.radius`, `button.text-transform`, `input.variant`) or a style knob, not as overrides scattered in code.
3. Check it against accessibility (e.g. uppercase labels hurt readability for long text; outlined inputs still need 3:1 boundaries).
4. Document the decision in the component spec.

## 7. Verification
- Render each component in every variant × state × theme on a sample page (the `docs` export has a starter) and screenshot it.
- Check keyboard navigation and focus order where you can run the code.
- If design-lens is available, run its Create-mode self-check on the components.
