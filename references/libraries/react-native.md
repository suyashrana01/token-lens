# Adapter — React Native (incl. Expo)

**Export**: `--targets react-native` → `tokens.ts`

## Use
```tsx
import { useColorScheme, Pressable, Text } from 'react-native';
import { colors, space, radius, type } from './tokens';

const c = useColorScheme() === 'dark' ? colors.dark : colors.light;

<Pressable style={({ pressed }) => ({
  backgroundColor: pressed ? c.actionPrimaryPressed : c.actionPrimary,
  paddingHorizontal: space.s400, minHeight: 48, borderRadius: radius.md, justifyContent: 'center' })}
  accessibilityRole="button">
  <Text style={[type.label, { color: c.textOnAccent }]}>Send invites</Text>
</Pressable>
```
- `type` switches between the iOS and Android scales with `Platform.select`.
- Put `c` in a React context (a `ThemeProvider`) rather than calling `useColorScheme` in every component.

## NativeWind (Tailwind for RN)
Use the Tailwind export (v3 config for NativeWind v4) with the same utility names; provide light/dark values through NativeWind's CSS variable support (`vars()`), keyed by the same `--ds-*` names.

## Rules
- Keep `allowFontScaling` on; use `maxFontSizeMultiplier` only where layout truly can't grow (and never for body text).
- Touch targets ≥ 44pt / 48dp (`hitSlop` for small icons).
- Native components (pickers, date pickers, alerts, sheets) per platform under the hybrid strategy.
