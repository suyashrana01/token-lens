# Token Lens

**An AI agent skill that builds a fully tokenised, accessible design system from a client's brand and requirements, and delivers it in the formats and UI library the client actually uses.**

Light and dark themes · web, iOS and Android type scales · WCAG 2.2 checked by script · W3C DTCG tokens · exports to Figma variables, CSS, Tailwind (v3/v4), shadcn/ui, MUI, SwiftUI, Jetpack Compose, Flutter and React Native · components in the client's own library.

![Docs page generated for a sample brand, in light and dark](examples/acme/docs-preview.png)

---

## What it does

1. **Intake**: turns client requirements into a short System brief covering brand, platforms, stack and versions, platform strategy, themes, style, accessibility target and deliverables.
2. **Generate**: builds OKLCH colour ramps around the exact brand colour, maps semantic tokens separately for light and dark, and moves each token along its ramp until every contrast pair passes. Typography follows each platform's standard: rem on the web, Dynamic Type on iOS, Material 3 roles on Android.
3. **Validate**: checks naming, layering, aliases and 100+ contrast pairs in both themes.
4. **Export**: one source becomes ten targets.
5. **Components**: built in the client's library (shadcn `cva` variants, MUI theme overrides, SwiftUI `ButtonStyle`, Compose `MaterialTheme`…), using tokens only.
6. **Document**: a docs page with swatches, contrast ratios, type specimens and a live component sample in both themes.

## One system, three platforms

About 80% of a system is shared. Token Lens keeps one token source and adds a platform layer. You choose the strategy:

| Strategy | Shared | Native |
|---|---|---|
| Native | Brand, colour roles, spacing | Type, all components, navigation |
| **Hybrid** (default) | Brand, colour, spacing, content components | Type scale, navigation, system controls |
| Unified | Everything visual | System behaviours only |

## Quick start

```bash
# 1. Describe the brand
cp templates/config.example.json config.json   # set brand.primary, platforms, style

# 2. Generate and validate
python3 scripts/generate.py config.json --out tokens/
python3 scripts/validate.py tokens/

# 3. Export what the client uses
python3 scripts/export.py tokens/ --out build/ --targets css,shadcn,swiftui,compose,docs
```

No dependencies beyond Python 3. See `examples/acme/` for a complete generated system.

## Naming (easy to read, the same everywhere)

```
color.bg.surface        color.text.secondary     color.action.primary-hover
color.status.error      space.400 (16px)         radius.md
type.body               shadow.raised            motion.duration.fast
```

| Token | CSS | Tailwind | SwiftUI | Compose |
|---|---|---|---|---|
| `color.text.secondary` | `--ds-color-text-secondary` | `text-fg-secondary` | `DS.Color.textSecondary` | `DS.colors.textSecondary` |
| `space.400` | `--ds-space-400` | `p-4` | `DS.Space.s400` | `DSSpace.s400` |
| `type.body` | `.type-body` | `text-body` | `DS.Font.body` | `DSType.body` |

## Install the skill

- **Claude (claude.ai)**: download `token-lens.skill` from Releases and add it in your skills settings, if your plan and organization allow it.
- **Claude Code**: `git clone https://github.com/suyashrana01/token-lens ~/.claude/skills/token-lens`
- **Google Antigravity**: `git clone https://github.com/suyashrana01/token-lens ~/.gemini/config/skills/token-lens`, or `<project>/.agents/skills/token-lens`
- **Other agents**: point the agent at `SKILL.md`.

Then ask, for example:

> Create a design system for <product>. Brand #XXXXXX. Web: Next.js + Tailwind v4 + shadcn/ui. Apps: SwiftUI and Jetpack Compose. Light and dark, WCAG AA, soft corners. Deliver Figma variables, code and docs.

## What's inside

```
token-lens/
├── SKILL.md                    Process, modes, rules
├── references/
│   ├── 01-intake.md            Questions, defaults, System brief, config fields
│   ├── 02-architecture-naming.md  Tiers, naming pattern, canonical tokens, modes
│   ├── 03-color.md             OKLCH ramps, light/dark mapping, WCAG pairs, brand-fail options
│   ├── 04-typography.md        Web / iOS / Android scales and rules
│   ├── 05-foundations.md       Spacing, sizing, radius, elevation, motion, layout
│   ├── 06-platforms.md         iOS vs Android differences, strategies, cross-platform frameworks
│   ├── 07-components.md        Inventory, spec template, states, accessibility, client overrides
│   ├── 08-outputs-figma-docs.md  Outputs, Figma variables, docs, governance
│   ├── 09-audit-migrate.md     Tokenising an existing product
│   └── libraries/              shadcn, Tailwind, MUI, SwiftUI, Compose, Flutter, React Native, CSS, others, template
├── scripts/                    generate.py · validate.py · export.py · tokenlib.py
├── templates/config.example.json
├── examples/acme/              Config, tokens, report, all exports, docs preview
└── evals/                      Automated checks + behavioural test prompts
```

## Works with Design Lens

[Design Lens](https://github.com/suyashrana01/design-lens) designs and audits screens. Token Lens builds the system those screens use. With both installed, Design Lens's design-system lens checks screens against your tokens.

## Credits

- [W3C Design Tokens Community Group](https://www.designtokens.org/): Format Module 2025.10
- [WCAG 2.2](https://www.w3.org/TR/WCAG22/), W3C
- [Apple Human Interface Guidelines](https://developer.apple.com/design/human-interface-guidelines/)
- [Material Design 3](https://m3.material.io/)
- Björn Ottosson: [Oklab](https://bottosson.github.io/posts/oklab/)
- [Tailwind CSS](https://tailwindcss.com/), [shadcn/ui](https://ui.shadcn.com/), [MUI](https://mui.com/), [Style Dictionary](https://styledictionary.com/)

Not affiliated with or endorsed by any of these projects.

## License

MIT. Suyash Rana.
