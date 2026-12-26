import SwiftUI

// One exported theme, as the tests use it: colours, type, metrics and the base animation.
public struct ThemeEntry: Identifiable {
    public let id: String
    public let label: String
    public let dark: Bool
    public let background: Color
    public let surface: Color
    public let ink: Color
    public let muted: Color
    public let line: Color
    public let accent: Color
    public let onAccent: Color
    public let title: Font
    public let body: Font
    public let caption: Font
    public let mono: Font
    public let minTapTarget: CGFloat
    public let radiusCard: CGFloat
    public let radiusButton: CGFloat
    public let animation: Animation
}

// A sample card in one theme: grounds, inks, type scale, radii and the tap target.
public struct ThemeSample: View {
    public let entry: ThemeEntry

    public init(entry: ThemeEntry) {
        self.entry = entry
    }

    public var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text(entry.label).font(entry.title).foregroundStyle(entry.ink)
            Text(entry.id).font(entry.mono).foregroundStyle(entry.muted)
            Text("Body text in the theme's own ink.").font(entry.body).foregroundStyle(entry.ink)
            HStack(spacing: 8) {
                Text("Continue")
                    .font(entry.body)
                    .foregroundStyle(entry.onAccent)
                    .padding(.horizontal, 16)
                    .frame(minHeight: entry.minTapTarget)
                    .background(entry.accent, in: RoundedRectangle(cornerRadius: entry.radiusButton))
                Text("Details")
                    .font(entry.caption)
                    .foregroundStyle(entry.ink)
                    .padding(.horizontal, 16)
                    .frame(minHeight: entry.minTapTarget)
                    .overlay(RoundedRectangle(cornerRadius: entry.radiusButton).stroke(entry.line))
            }
        }
        .padding(16)
        .background(entry.surface, in: RoundedRectangle(cornerRadius: entry.radiusCard))
        .padding(16)
        .background(entry.background)
        .environment(\.colorScheme, entry.dark ? .dark : .light)
        .animation(entry.animation, value: entry.id)
    }
}
