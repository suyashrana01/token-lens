# Adapter — any other library

For libraries without an exporter (Chakra UI, Ant Design, Mantine, Radix Themes, Bootstrap, Vuetify, Angular Material, PrimeNG, Fluent UI, NativeBase, Tamagui…):

## Method
1. **Find the theme API** for the installed version (read the client's `package.json` and the library's theming docs). Note how it handles dark mode (CSS variables, a colour-mode provider, separate themes).
2. **Prefer CSS variables**: if the library accepts CSS values in its theme, point it at `var(--ds-…)` from `tokens.css`; light/dark then comes for free.
3. **Map roles, not values**: build a mapping table from the library's slots to semantic tokens, like the shadcn and MUI tables. Every library slot must map to a semantic token.
4. **Export the values** the library needs if it computes colours at build time (e.g. palette generators): resolve tokens per theme with `scripts/tokenlib.py` (`Resolver(...).hex(path)`) and write the theme file.
5. **Override component defaults through the theme** (component tokens or style overrides), not per instance.
6. **Validate**: re-check any colour the library derives itself (hover shades, tints) — derived colours may fail contrast. Override them with token values where they do.

## Quick pointers
| Library | Theme entry point | Dark mode |
|---|---|---|
| Chakra UI v3 | `createSystem(defaultConfig, { theme: { tokens, semanticTokens } })` — semantic tokens take `{ base, _dark }` | built-in colour mode |
| Ant Design v5 | `ConfigProvider theme={{ token: { colorPrimary, colorBgContainer, borderRadius, … }, components: { Button: {…} } }}` | `theme.darkAlgorithm` + explicit tokens |
| Mantine | `createTheme({ colors, primaryColor, fontFamily, radius, spacing })` + CSS variables resolver | `MantineProvider defaultColorScheme` |
| Bootstrap 5.3 | Sass variables or `--bs-*` CSS variables | `data-bs-theme="dark"` |
| Vuetify 3 | `createVuetify({ theme: { themes: { light: { colors }, dark: { colors } } } })` | named themes |
| Angular Material | Sass theme with `mat.theme()` / system variables | `color-scheme` |

Verify these against the installed version; theming APIs change between major versions.

Write the mapping into a new adapter file (copy `_adapter-template.md`) so the next project can reuse it.
