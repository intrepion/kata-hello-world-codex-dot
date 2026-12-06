import XCTest

final class GreetingTests: XCTestCase {
    @MainActor
    func testLaunchShowsGreeting() {
        let app = XCUIApplication()
        app.launch()
        XCTAssertTrue(app.staticTexts["Hello, World!"].waitForExistence(timeout: 5))
    }
}
