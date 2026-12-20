# Adapter — Jetpack Compose (Android, Material 3)

**Export**: `--targets compose --package com.client.design [--namespace DS]` → `Tokens.kt`

## Install
Add `Tokens.kt` to a `design` module; dependency on `androidx.compose.material3`. Wrap the app:
```kotlin
setContent { DSTheme { AppNavHost() } }
```
`DSTheme` provides the Material 3 colour scheme and typography (so standard components pick up the tokens) and `LocalDSColors` with every semantic token.

## Use
```kotlin
Text("Invite teammates", style = DSType.title, color = DS.colors.textPrimary)

Button(
    onClick = onSend,
    colors = ButtonDefaults.buttonColors(containerColor = DS.colors.actionPrimary, contentColor = DS.colors.textOnAccent),
    shape = RoundedCornerShape(DSRadius.full),              // Material buttons are fully rounded by default
    modifier = Modifier.heightIn(min = 48.dp)               // Android touch target
) { Text("Send invites") }
```

## Mapping to Material 3 roles
`primary`/`onPrimary` → action.primary / text.on-accent · `primaryContainer`/`onPrimaryContainer` → action.primary-subtle / action.on-primary-subtle · `background`/`surface` → bg.canvas / bg.surface · `surfaceVariant`/`onSurfaceVariant` → bg.surface-sunken / text.secondary · `outline`/`outlineVariant` → border.default / border.subtle · `error`/`onError` → action.destructive / action.on-destructive · `errorContainer`/`onErrorContainer` → status.error-subtle / status.error · `inverseSurface` → bg.inverse · `scrim` → bg.overlay.
Typography: each type role maps to its Material role (`bodyMedium`, `titleLarge`…).

## Platform rules
- Text in **sp**, everything else in **dp**; test at 200% font scale.
- Keep Material behaviours: ripple/state layers, predictive back, edge-to-edge with insets.
- **Dynamic colour** (Material You wallpaper colours): off by default, because it replaces brand colours. If the client wants it, use `dynamicLightColorScheme(context)` on Android 12+ for neutral surfaces only and keep brand tokens for primary actions — and re-check contrast.
- Minimum touch target 48 × 48dp (`Modifier.minimumInteractiveComponentSize()`).
- Custom fonts: put files in `res/font` and replace `FontFamily.Default` in `Tokens.kt` (marked TODO when a brand font is configured).

## Views (XML)
Generate `colors.xml` (`values/` and `values-night/`) from the same hex values with token names in snake_case (`color_text_primary`), and map to `Theme.Material3` attributes.
