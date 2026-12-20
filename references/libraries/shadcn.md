# Adapter — shadcn/ui (Tailwind v4)

**Export**: `--targets css,shadcn` → `tokens.css`, `shadcn-globals.css`

## Install
1. Copy `tokens.css` next to your global stylesheet (e.g. `app/tokens.css`).
2. Replace the theme parts of `globals.css` (the `:root`, `.dark` and `@theme inline` blocks the shadcn CLI created) with the contents of `shadcn-globals.css`. Keep any other rules you added.
3. Dark mode: tokens switch on `.dark` (what shadcn's theme provider / `next-themes` toggles) and on `[data-theme="dark"]`. With `next-themes`, use `attribute="class"`.
4. Confirm `components.json` has `"tailwind": { "cssVariables": true }` (the default).

## How variables map
| shadcn | token |
|---|---|
| `--background` / `--foreground` | `bg.canvas` / `text.primary` |
| `--card` / `--popover` | `bg.surface` / `bg.surface-raised` |
| `--primary` / `--primary-foreground` | `action.primary` / `text.on-accent` |
| `--secondary`, `--accent` | `action.secondary`, `action.secondary-hover` |
| `--muted` / `--muted-foreground` | `bg.surface-sunken` / `text.secondary` |
| `--destructive` (+ `-foreground` for older components) | `action.destructive` / `action.on-destructive` |
| `--border` / `--input` / `--ring` | `border.subtle` / `border.default` / `border.focus` |
| `--chart-1…5` | `dataviz.categorical-1…5` |
| `--sidebar-*` | surface, primary and accent tokens |
| `--radius` | `radius.lg`; `rounded-sm…2xl` are remapped to the token radius scale |

Extras exposed as utilities: `bg-success-subtle`, `text-error`, `text-fg-secondary`, `bg-surface-raised`, `text-link`, etc.

## Components
shadcn components already use `bg-primary`, `text-muted-foreground`, `border-input`, `ring-ring` — they pick up the tokens with no edits. Add variants with `cva`, using token utilities only:

```tsx
// components/ui/button.tsx — add to the existing variants
variant: {
  default: "bg-primary text-primary-foreground hover:bg-primary-hover active:bg-primary-pressed",
  success: "bg-success-solid text-on-success-solid hover:opacity-90",
  outline: "border border-input bg-background hover:bg-accent",
  // …
},
size: {
  default: "h-10 px-4 text-label",   // control.height.md = 40 (comfortable)
  sm: "h-9 px-3",
  lg: "h-12 px-6",
}
```
- Keep Radix/Base UI accessibility behaviour intact; style only.
- Client wants pill buttons → `rounded-full` on the button base class (or set `radius_style: pill` and use `rounded-[var(--ds-button-radius)]`).
- Never use Tailwind palette classes (`bg-blue-600`) in components.

## Checks
- `npx @tailwindcss/cli -i app/globals.css -o /tmp/out.css` compiles without errors.
- Toggle `.dark` and screenshot a page with buttons, inputs, a dialog and a toast in both themes.
