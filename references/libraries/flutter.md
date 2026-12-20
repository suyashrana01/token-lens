# Adapter — Flutter

**Export**: `--targets flutter [--namespace DS]` → `tokens.dart`

## Install
```dart
MaterialApp(
  theme: dsTheme(Brightness.light),
  darkTheme: dsTheme(Brightness.dark),
  themeMode: ThemeMode.system,
  home: const Home(),
);
```
Access semantic tokens anywhere: `final c = Theme.of(context).extension<DSColors>()!;` → `c.textSecondary`.

## Use
```dart
Text('Invite teammates', style: DSType.title.copyWith(color: c.textPrimary));
FilledButton(
  style: FilledButton.styleFrom(backgroundColor: c.actionPrimary, foregroundColor: c.textOnAccent,
      minimumSize: const Size(48, 48), shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(DSRadius.md))),
  onPressed: onSend, child: const Text('Send invites'));
```

## Platform feel
- Under the hybrid or native strategy, use `.adaptive` constructors (`Switch.adaptive`, `CircularProgressIndicator.adaptive`, `showAdaptiveDialog`) or Cupertino widgets on iOS, and Material widgets on Android.
- `DSType` uses the Android scale by default; for iOS, export again with only `ios` in the platforms, or select styles with `Theme.of(context).platform`.
- Text scaling: respect `MediaQuery.textScalerOf(context)`; avoid fixed heights around text.
