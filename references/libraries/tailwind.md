# Adapter — Tailwind CSS (v4 and v3)

**Check the version first** (`package.json` → `tailwindcss`). v4 uses CSS `@theme`; v3 uses `tailwind.config.js`.

## v4 — `--targets css,tailwind`
- `tailwind.css` imports Tailwind and `tokens.css`, adds a `dark` variant (`[data-theme=dark]` or `.dark`), and maps tokens in `@theme inline`. Use it as (or import it from) your main stylesheet.
- Spacing: `--spacing: 0.25rem`, so the default scale matches the tokens (`p-4` = `space.400` = 16px, `gap-6` = `space.600`).
- Breakpoints are written as literal rem values (media queries can't read variables).

## v3 — `--targets css,tailwind --tailwind 3`
- `tailwind.config.js` extends colours, radius, font family, font sizes, shadows and screens with `var(--ds-…)` references. Load `tokens.css` globally. Dark mode uses `darkMode: ['selector', '[data-theme="dark"]']`.

## Utility names
| Utility | Token |
|---|---|
| `bg-canvas`, `bg-surface`, `bg-surface-raised`, `bg-surface-sunken`, `bg-inverse` | backgrounds |
| `text-fg`, `text-fg-secondary`, `text-fg-tertiary`, `text-fg-on-accent`, `text-link` | text |
| `border-border`, `border-border-subtle`, `border-border-strong`, `ring-focus` | borders and focus |
| `bg-primary`, `hover:bg-primary-hover`, `bg-primary-subtle`, `text-on-primary-subtle` | primary action |
| `bg-secondary`, `bg-destructive`, `text-on-destructive` | other actions |
| `text-error`, `bg-error-subtle`, `bg-error-solid`, `text-on-error-solid` (same for success, warning, info) | status |
| `text-display` … `text-caption`, `text-code` | composite type (size, line height, weight, tracking) |
| `rounded-xs` … `rounded-2xl`, `rounded-full` | radius |
| `shadow-raised`, `shadow-overlay`, `shadow-modal` | elevation |
| `bg-chart-1` … `bg-chart-8` | data viz |

## Rules
- Don't use Tailwind's built-in palette (`bg-gray-100`, `text-blue-600`) in product code; optionally remove it with `--color-*: initial;` in `@theme` so only token colours exist.
- Don't use arbitrary values (`p-[13px]`, `text-[#333]`); add a token instead.
- Keep the `ds` prefix on the CSS variables to avoid clashing with Tailwind's own `--color-*` theme variables.

## Example
```html
<div class="bg-surface border border-border-subtle rounded-lg p-6 shadow-raised">
  <h3 class="text-title text-fg">Invite teammates</h3>
  <p class="text-body-small text-fg-secondary">People you invite can edit projects.</p>
  <button class="h-10 px-4 rounded-md bg-primary text-fg-on-accent hover:bg-primary-hover focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus">Send invites</button>
</div>
```
