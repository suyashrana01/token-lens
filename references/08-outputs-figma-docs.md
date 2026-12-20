# 8 — Outputs, Figma variables, docs and governance

## Outputs by target

| Target | File | For |
|---|---|---|
| (source) | `tokens/*.json` | DTCG 2025.10 token files; feed Style Dictionary, Tokens Studio, or other DTCG tools |
| css | `tokens.css` | Any web stack; `--ds-*` custom properties; themes via `[data-theme]`, `.dark` and `prefers-color-scheme`; type utility classes; reduced-motion handling |
| tailwind | `tailwind.css` (v4) / `tailwind.config.js` (v3) | Tailwind utilities: `bg-surface`, `text-fg-secondary`, `border-border`, `text-body`, `rounded-md`, `shadow-raised` |
| shadcn | `shadcn-globals.css` | shadcn/ui variables mapped to semantic tokens + extras |
| mui | `mui-theme.ts` | MUI v6+ `createTheme` with light/dark `colorSchemes` |
| swiftui | `Tokens.swift` | `DS.Color.*` (dynamic light/dark), `DS.Font.*` (Dynamic Type), `DS.Space.*`, `DS.Radius.*` |
| compose | `Tokens.kt` | `DSTheme {}`, Material 3 colour schemes and typography, `DS.colors.*`, `DSSpace`, `DSRadius` |
| flutter | `tokens.dart` | `DSColors` ThemeExtension, `dsTheme(Brightness)`, `DSSpace`, `DSType` |
| react-native | `tokens.ts` | `colors.light/dark`, `space`, `radius`, platform `type` |
| figma | `figma-variables.json` | Figma variable collections and modes |
| docs | `docs.html` | Swatches with contrast, type specimens, spacing, component sample in both themes |

## Figma variables
Collections created from `figma-variables.json`:

| Collection | Modes | Contents |
|---|---|---|
| Primitives | Value | All ramps. **Scopes empty** → hidden from Figma's pickers, so designers can only choose semantic variables |
| Color | Light, Dark | Semantic colours as **aliases** to Primitives, with scopes (text → Text fill; bg/action → Frame and Shape fill; border → Stroke) |
| Foundations | Value | Spacing (Gap, Width/Height), radius (Corner radius), sizes |
| Typography | Web, iOS, Android | Per role: font-size, line-height (px), font-weight, letter-spacing, font-family |

With a Figma connector that can write to the file:
1. Create the collections and modes in the order above (Primitives first, so aliases resolve).
2. Create variables with their scopes and per-mode values or aliases.
3. Optionally create text styles per role that bind to the Typography variables, and set the frame's Color mode to preview Light/Dark.
4. Screenshot a sample frame in each mode to verify.
Ask before writing to a client's file. Modes per collection are limited by the Figma plan; if the plan allows fewer modes than needed, split collections (e.g. Typography Web / Typography Mobile) and say so.

## Docs page
`docs.html` is a starting point. For a full docs site add: usage guidance per token group, do/don't examples, component pages (spec from `07-components.md`), the System brief, and the changelog. Render and check it in both themes.

## Governance
- **Versioning** (semver): major — renamed/removed tokens or changed meaning; minor — new tokens, themes, platforms; patch — value tweaks that keep meaning and pass validation.
- **Deprecation**: keep the old name as an alias for at least one minor version with `$deprecated` (DTCG) and a note naming the replacement; remove in the next major.
- **Changelog**: every release lists added / changed / deprecated / removed tokens, plus the validation result.
- **Ownership**: name who approves new tokens; new tokens need a real use case in at least one component or screen.
- **CI**: run `validate.py --strict` on every change to the tokens; regenerate exports in CI rather than committing hand edits.
- **Requests**: a lightweight template — need, proposed name, tier, values per theme/platform, where it's used.
