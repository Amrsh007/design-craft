import SwiftUI
import XCTest
@testable import ThemeCheck

final class ThemeCheckTests: XCTestCase {
    func testEveryThemeIsListedOnce() {
        XCTAssertGreaterThanOrEqual(allThemes.count, 100)
        XCTAssertEqual(Set(allThemes.map(\.id)).count, allThemes.count)
    }

    @MainActor
    func testEveryThemeDrawsASampleScreen() throws {
        for entry in allThemes {
            let renderer = ImageRenderer(content: ThemeSample(entry: entry).frame(width: 360))
            renderer.scale = 1
            let image = try XCTUnwrap(renderer.cgImage, "No image for \(entry.id)")
            XCTAssertGreaterThan(image.width, 0, entry.id)
            XCTAssertGreaterThan(image.height, 0, entry.id)
        }
    }
}
