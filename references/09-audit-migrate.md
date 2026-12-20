# 9 — Auditing and migrating an existing system

For clients with existing styles: a Figma file, CSS/SCSS, a Tailwind config, an MUI theme, native colour assets, or an older token file.

## 1. Inventory
Collect every value in use:
- **Code**: search for hex/rgb/hsl colours, px/rem values, font sizes, shadows, radii, z-indexes (`grep -rEo '#[0-9a-fA-F]{3,8}\b'` etc.). Count occurrences per value.
- **Figma**: list colour/text/effect styles and variables, and detached or unstyled layers (via a Figma connector where available).
- **Native**: asset catalogs (`.xcassets` colour sets), `colors.xml`, theme files.

## 2. Cluster
- Group near-duplicate colours (contrast-identical or ΔE small — e.g. #1A73E8 vs #1B74E9) and pick one per cluster.
- Group spacing values to the nearest step of the 4px scale (flag outliers like 13px, 22px).
- Group font sizes to the platform type roles.
- Note values that only appear once — often mistakes.

## 3. Map to roles
For each kept value, decide its **role** (text secondary, surface, border default, primary action…) from where it's used, not what it looks like. Produce a migration table:

| Old | Uses | New token | Notes |
|---|---|---|---|
| `#6B7280`, `#6B7281` | 214 | `color.text.secondary` | merged |
| `$grey-light` | 37 | `color.border.subtle` | renamed (role) |
| `13px` | 4 | `space.300` (12) | rounded to scale |

## 4. Generate and validate
Use the brand colour(s) to run `generate.py`, then adjust semantic mappings to match approved existing choices where they pass validation. Run `validate.py`. Report failing legacy pairs with ratios and fixes.

## 5. Migrate safely
- Ship the new tokens **alongside** the old names: aliases from old names to new tokens (CSS custom properties, SCSS variables, or a compatibility layer), marked deprecated.
- Migrate screen by screen or component by component; track progress (count of hardcoded values over time).
- Provide codemods or find-and-replace lists for the most common values.
- Remove the compatibility layer in the next major version.

## 6. Audit report
Summarise: values found vs. tokens after clustering, accessibility failures fixed, naming changes, risk areas, and the migration plan with phases.
