# Changelog

Semantic versioning: major for renamed/removed tokens or output changes that break existing projects; minor for new tokens, exporters, adapters or platforms; patch for fixes.

## [1.0.0] — 2026-12-21
### Added
- Skill process with four modes: new system, extend, components, audit/migrate.
- Intake questions, defaults and System brief; config with brand, on-accent preference, neutral tint, AA/AAA, platforms, fonts, corner style and density.
- Generator: OKLCH ramps with the exact brand anchored; semantic light and dark themes solved for WCAG 2.2 contrast; status and data-viz palettes; foundations; web, iOS (Dynamic Type) and Android (Material 3) typography; component tokens; manifest and report.
- Validator: naming, layering, alias resolution and cycles per theme and platform, 100+ contrast pairs, AAA mode, strict mode.
- Exporters: CSS, Tailwind v4 and v3, shadcn/ui, MUI v6+, SwiftUI, Jetpack Compose, Flutter, React Native, Figma variables, docs page.
- References: architecture and naming, colour, typography, foundations, platforms (iOS vs Android, native/hybrid/unified strategies), components, outputs and Figma, governance, audit/migration.
- Library adapters: shadcn/ui, Tailwind, MUI, SwiftUI, Compose, Flutter, React Native, plain CSS, other libraries, adapter template.
- Example system (Acme Finance), automated evals and behavioural test prompts.
