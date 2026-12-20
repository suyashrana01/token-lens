# Adapter — MUI (Material UI)

**Export**: `--targets mui` → `mui-theme.ts` (MUI v6+; uses `cssVariables` and `colorSchemes`). For MUI v5, build two themes (`createTheme({ palette: { mode: 'light', … } })` and dark) from the same palette values.

## Install
```tsx
import { ThemeProvider } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import { theme } from './mui-theme';

<ThemeProvider theme={theme} defaultMode="system">
  <CssBaseline />
  <App />
</ThemeProvider>
```
Switch themes with `useColorScheme()`; the export sets `colorSchemeSelector: 'data-theme'`, matching `tokens.css`.

## Mapping
| MUI | Token |
|---|---|
| `palette.primary.main / dark / contrastText` | `action.primary` / `action.primary-hover` / `text.on-accent` |
| `palette.error|warning|info|success.main / contrastText` | `status.<s>-solid` / `status.on-<s>-solid` |
| `palette.background.default / paper` | `bg.canvas` / `bg.surface` |
| `palette.text.primary / secondary / disabled` | text tokens |
| `palette.divider` | `border.subtle` |
| `typography.h1…h4, body1, body2, subtitle1, button, caption` | web type roles |
| `shape.borderRadius` | `radius.md` |
| `spacing` | 4 (so `theme.spacing(4)` = 16px = `space.400`) |

## Components
Customise through the theme, not per-instance `sx`:
```ts
components: {
  MuiButton: {
    defaultProps: { disableElevation: true },
    styleOverrides: { root: { borderRadius: 'var(--ds-button-radius)', textTransform: 'none', minHeight: 40 } },
  },
  MuiOutlinedInput: {
    styleOverrides: { notchedOutline: { borderColor: 'var(--ds-color-border-default)' } },
  },
}
```
If `tokens.css` is loaded, `var(--ds-…)` works inside overrides; otherwise use `theme.vars.palette.*`.

## Notes
- MUI computes `light`/`dark` variants automatically when missing; the export provides explicit values so contrast stays verified.
- Status colours not in MUI's palette (subtle backgrounds) are available as CSS variables from `tokens.css`, or add them with `palette.augmentColor` / module augmentation.
