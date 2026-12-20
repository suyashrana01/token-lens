# Adapter — Plain CSS, SCSS, CSS-in-JS

**Export**: `--targets css` → `tokens.css`

## Use
```css
@import "./tokens.css";
.card { background: var(--ds-color-bg-surface); border: 1px solid var(--ds-color-border-subtle);
        border-radius: var(--ds-radius-lg); padding: var(--ds-space-600); box-shadow: var(--ds-shadow-raised); }
.card__title { /* or use class="type-title" */ font: var(--ds-type-title-font-weight) var(--ds-type-title-font-size)/var(--ds-type-title-line-height) var(--ds-type-title-font-family); }
.button:focus-visible { outline: var(--ds-border-focus-width) solid var(--ds-color-border-focus); outline-offset: var(--ds-border-focus-offset); }
```
- Theme switching: set `data-theme="light|dark"` on `<html>`, add the `.dark` class, or do nothing and follow `prefers-color-scheme`.
- Type utility classes `.type-body`, `.type-heading-1`… are included.
- SCSS: reference the CSS variables (`$surface: var(--ds-color-bg-surface)`), don't copy values into SCSS variables — runtime theming needs the CSS variables.
- CSS-in-JS (styled-components, Emotion, vanilla-extract, Panda): reference the same variables in theme objects, so light/dark switching stays in CSS.
- Web Components / Shadow DOM: custom properties inherit through shadow roots, so `tokens.css` on the page themes them.
