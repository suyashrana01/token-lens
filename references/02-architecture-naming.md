# 2 — Architecture and naming

## Three tiers

| Tier | File(s) | Named for | Example | Used by |
|---|---|---|---|---|
| **Primitive** | `primitives.json` | What it is | `color.blue.600` | Semantic tokens only |
| **Semantic** | `semantic.light.json`, `semantic.dark.json`, `foundations.json`, `typography.<platform>.json` | Its job | `color.text.secondary`, `space.400`, `type.body` | Designs, code, components |
| **Component** | `components.json` | A part of a component | `button.primary.bg.hover` | Component implementations |

Rules:
- Semantic colour tokens **alias** primitives; they never hold raw values (exception: data-viz palettes, which are generated per theme).
- Component tokens alias semantic or foundation tokens; never primitives.
- Create a component token only when a component needs to diverge from the semantic default or needs a stable hook for theming (e.g. button radius). Don't mirror every semantic token per component.
- Themes swap **values**, never names. Platforms swap **sizes and units**, never names.

## Naming pattern

```
<category>.<role>.<variant>-<state>
color.action.primary-hover
color.status.error-subtle
type.heading-1
button.primary.bg.pressed
```

- **Categories**: color, space, size, radius, border, shadow, opacity, z, motion, breakpoint, font, type, layout, control, dataviz; components by name (button, input, card…).
- **Plain words**: bg, text, icon, border, action, status, surface, canvas, inverse, subtle, strong, on-*.
- **States** (fixed list, fixed order): default, hover, pressed, focus, selected, disabled.
- **"on-X"** means "content placed on X" (`text.on-accent` sits on `action.primary`; `status.on-error-solid` sits on `status.error-solid`).
- **Scales**: numbers for continuous scales (`space.400`, `color.blue.600`), t-shirt sizes for small sets (`radius.md`, `size.icon.lg`). Don't mix within a category.
- **Spacing numbers**: the number ÷ 100 = units of 4px, so `space.400` = 4 units = 16px and `space.050` = half a unit = 2px. Read "400" as "4 units".
- **Lowercase kebab-case** segments; no spaces, camelCase or underscores in source names.
- **No colour words in semantic names** (no `color.text.grey`); `brand` is allowed as a role.

## Canonical semantic colour set

| Group | Tokens |
|---|---|
| Backgrounds | `bg.canvas` (page), `bg.surface` (cards), `bg.surface-raised` (menus, popovers), `bg.surface-sunken` (wells, table headers), `bg.inverse`, `bg.disabled`, `bg.overlay` (scrim) |
| Text | `text.primary`, `text.secondary`, `text.tertiary`, `text.disabled`, `text.inverse`, `text.on-accent`, `text.link`, `text.link-hover` |
| Icons | `icon.primary`, `icon.secondary` |
| Borders | `border.subtle` (dividers, decorative), `border.default` (control boundaries, 3:1), `border.strong`, `border.focus` |
| Actions | `action.primary` (+ `-hover`, `-pressed`, `-subtle`), `action.on-primary-subtle`, `action.secondary` (+ `-hover`), `action.destructive` (+ `-hover`), `action.on-destructive` |
| Status (× success, warning, error, info) | `status.<s>` (text/icon), `status.<s>-subtle` (tinted bg), `status.<s>-solid` (strong bg), `status.on-<s>-solid` |
| Brand | `brand.accent` — the exact brand colour for large or decorative use |
| Data viz | `dataviz.categorical-1…8` |

`text.disabled` and `border.subtle` are intentionally exempt from contrast minimums (WCAG exempts inactive components and decoration). Don't use them for anything a user needs to read or identify.

## How names appear in each output

| Source | CSS | Tailwind | Swift | Kotlin | Flutter | RN |
|---|---|---|---|---|---|---|
| `color.text.secondary` | `--ds-color-text-secondary` | `text-fg-secondary` | `DS.Color.textSecondary` | `DS.colors.textSecondary` | `DSColors.light.textSecondary` | `colors.light.textSecondary` |
| `space.400` | `--ds-space-400` | `p-4` | `DS.Space.s400` | `DSSpace.s400` | `DSSpace.s400` | `space.s400` |
| `type.body` | `.type-body` | `text-body` | `DS.Font.body` | `DSType.body` | `DSType.body` | `type.body` |

The `ds` prefix and `DS` namespace are configurable (`--prefix`, `--namespace`). Keep a prefix on the web: without one, names clash with Tailwind's own `--color-*` variables.

## Modes

| Dimension | Values | Where |
|---|---|---|
| Theme | light, dark (+ high-contrast) | `semantic.<theme>.json` |
| Platform | web, ios, android | `typography.<platform>.json` (+ platform component tokens) |
| Brand (optional) | per brand | separate primitives + semantic per brand |
| Density (optional) | compact, comfortable, spacious | `control.height.*` |

Resolve order: primitives → foundations → semantic.<theme> → typography.<platform> → components (`manifest.json`). The DTCG Resolver Module (2025.10) standardises multi-context resolution; the manifest is token-lens's simpler equivalent and can be converted.
