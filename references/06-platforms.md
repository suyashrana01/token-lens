# 6 — iOS, Android and web: what changes and what stays

## One skill, one system, a platform layer
About 80% of a design system is shared: brand colours, semantic roles, spacing, naming, accessibility rules, content. The platform layer changes type scales, units, controls, navigation, shape, elevation and motion. Separate skills per platform would drift apart; keep **one token source** and let each platform adapt.

## Does the look and feel change? Yes — in these places

| Area | iOS (Apple HIG) | Android (Material 3) |
|---|---|---|
| System font | SF Pro, Dynamic Type | Roboto / system font, sp scaling |
| Type sizes | Body 17pt | Body 14–16sp |
| Navigation | Tab bar at the bottom; navigation bar with back at the top left; large titles | Navigation bar (bottom) or rail/drawer; top app bar; system back gesture/button |
| Primary action | Filled button in content, or a bar button | Filled button; FAB for the screen's main action |
| Buttons | Filled, tinted, grey and plain styles; rounded-rectangle shapes; text buttons common | Filled, tonal, outlined, text, elevated; fully rounded by default |
| Lists | Inset grouped lists, disclosure chevrons, swipe actions | Full-width list items, leading icons/avatars, dividers optional |
| Dialogs and sheets | Centred alerts; action sheets from the bottom; sheets with detents | Dialogs; bottom sheets; snackbars for brief feedback |
| Controls | Switches (green "on" by default), pickers/wheels, segmented controls | Switches with thumb icons, menus, chips, segmented buttons |
| Elevation | Materials (blur and translucency) for bars and sheets | Tonal elevation (surface colour shifts), shadows on some components |
| Shape | Continuous corners | Shape scale (extra-small to extra-large, full) |
| Icons | SF Symbols | Material Symbols |
| Motion and haptics | Springs, interruptible; rich haptics | Easing/duration tokens; predictive back animation |
| Current design language | iOS 26 "Liquid Glass": translucent, adaptive system bars and controls | Material 3 Expressive: bolder shape, colour and motion options |

Native components already follow these languages. A token system should **feed** them (colours, type, spacing), not fight them — e.g. don't paint iOS tab bars or navigation bars with flat opaque colours that hide the system material, unless the client explicitly wants a fully custom look.

## Three strategies (choose in the brief)

| Strategy | What's shared | What's native | Good for | Watch out for |
|---|---|---|---|---|
| **Native** | Brand colours, semantic roles, spacing | Type scale, all components, navigation, shape, motion | Apps where platform familiarity matters most | Two component sets to maintain |
| **Unified** | Everything, including component look | Only system behaviours (back, gestures, keyboard) | Strong brands, design-led products, cross-platform frameworks | Feels "foreign" if conventions are ignored; still must support Dynamic Type / font scale |
| **Hybrid** (default) | Brand, colour, spacing, content components (cards, badges, banners, empty states) | Type scale, navigation, system controls (switches, pickers, dialogs, sheets), back behaviour | Most products | Decide component by component; document the decision |

**Hybrid decision rule**: if a component is part of how the OS works (navigation, dialogs, pickers, switches, share sheets, keyboards), make it native. If it's part of your product's content (cards, list rows, badges, charts, empty states, onboarding), make it branded and shared.

## Cross-platform frameworks
- **React Native**: tokens via `tokens.ts`; use `Platform.select` for type and per-platform component tokens; respect `useColorScheme()` and font scaling (`allowFontScaling`, `maxFontSizeMultiplier` used sparingly).
- **Flutter**: `tokens.dart` with a `ThemeExtension`; use Material widgets with the generated `ColorScheme`, and Cupertino widgets (or `.adaptive` constructors) where the strategy calls for native iOS feel.
- **Web views / PWA**: web tokens; on iOS respect safe areas (`env(safe-area-inset-*)`) and the 16px input rule.

## Platform-specific tokens
Put platform differences in component tokens with the **same names** per platform, e.g.:
```
button.radius          web: {radius.md}   ios: {radius.lg}   android: {radius.full}
button.height.md       web: 40            ios: 44            android: 40 (48dp touch target)
nav.bar.height         ios: 49 (tab bar)  android: 80 (navigation bar)
```
Keep these in `components.<platform>.json` if they diverge a lot, and document every divergence.

## Platform checklist
- [ ] Type uses the platform scale and supports Dynamic Type / font scaling
- [ ] Touch targets 44pt / 48dp
- [ ] Navigation follows the strategy; system back works on Android
- [ ] Dark mode follows the system setting by default; in-app override if requested
- [ ] Safe areas respected
- [ ] Haptics and motion respect reduced-motion settings
- [ ] Icons from one family per platform (or one custom family everywhere, by decision)
