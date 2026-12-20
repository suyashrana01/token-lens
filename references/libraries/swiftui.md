# Adapter — SwiftUI (iOS, iPadOS)

**Export**: `--targets swiftui [--namespace DS]` → `Tokens.swift`

## Install
Add `Tokens.swift` to the app target or a Swift package (`DesignSystem`). No assets needed: colours are dynamic (`UIColor { traits in … }`) and switch with the system appearance automatically.

## Use
```swift
Text("Invite teammates").font(DS.Font.title).foregroundStyle(DS.Color.textPrimary)
Text("People you invite can edit projects.").font(DS.Font.bodySmall).foregroundStyle(DS.Color.textSecondary)

struct PrimaryButtonStyle: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .font(DS.Font.label)
            .foregroundStyle(DS.Color.textOnAccent)
            .padding(.horizontal, DS.Space.s400)
            .frame(minHeight: 44)                                   // iOS touch target
            .background(configuration.isPressed ? DS.Color.actionPrimaryPressed : DS.Color.actionPrimary,
                        in: RoundedRectangle(cornerRadius: DS.Radius.md, style: .continuous))
    }
}
```

## Platform rules
- **Fonts use text styles**, so Dynamic Type works: `.system(.body)` for SF Pro, or `.custom(name, size:, relativeTo:)` for brand fonts (register the font files in `Info.plist`).
- Use `RoundedRectangle(cornerRadius:style: .continuous)` for the native iOS corner shape.
- Prefer native controls (Toggle, Picker, Menu, sheets, alerts, NavigationStack, TabView) under the hybrid strategy; tint them with `.tint(DS.Color.actionPrimary)`.
- Don't paint navigation and tab bars with opaque colours unless the brief asks for it; the system materials (including iOS 26 Liquid Glass) adapt to content and accessibility settings.
- Respect `@Environment(\.accessibilityReduceMotion)` and `\.colorSchemeContrast` (Increase Contrast).
- Minimum hit area 44 × 44pt.

## UIKit
Use the same hex values to create `UIColor(dynamicProvider:)` extensions, or add colour sets to the asset catalog (Any/Dark appearances); keep the token names.
