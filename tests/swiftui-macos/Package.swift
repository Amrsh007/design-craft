// swift-tools-version: 5.9
// Swift check package for the SwiftUI themes that scripts/export_tokens.py writes.
// Fill it first: python3 scripts/swiftui_check.py   Then: swift build && swift test (macOS 14, Xcode 16)
import PackageDescription

let package = Package(
    name: "ThemeCheck",
    // The exports use Animation.smooth / .snappy, which need these versions.
    platforms: [.macOS(.v14), .iOS(.v17), .tvOS(.v17)],
    products: [
        .library(name: "ThemeCheck", targets: ["ThemeCheck"]),
    ],
    targets: [
        .target(
            name: "ThemeCheck",
            // An exported theme that only warns today can fail tomorrow: keep the themes warning-free.
            swiftSettings: [.unsafeFlags(["-warnings-as-errors"])]
        ),
        .testTarget(
            name: "ThemeCheckTests",
            dependencies: ["ThemeCheck"]
        ),
    ]
)
