import XCTest

// iPhone, portrait. Run before replacing the example feature or adapt the selectors.
@MainActor
final class NavigationUITests: XCTestCase {
    let app = XCUIApplication()
    var tabs: XCUIElementQuery { app.tabBars.buttons }
    var first: XCUIElement { tabs.element(boundBy: 0) }

    override func setUp() { continueAfterFailure = false }

    func assertRoot(_ index: Int) {
        let button = tabs.element(boundBy: index)
        XCTAssertTrue(button.waitForExistence(timeout: 5))
        XCTAssertTrue(button.isSelected)
        XCTAssertTrue(button.isHittable)
    }

    func assertDetail() {
        XCTAssertTrue(app.navigationBars.buttons.firstMatch.waitForExistence(timeout: 5))
        XCTAssertFalse(first.exists && first.isHittable)
    }

    func testNavigation() {
        app.launch()
        assertRoot(0)
        let last = tabs.count - 1
        XCTAssertGreaterThan(last, 0)
        let row = app.cells.firstMatch
        XCTAssertTrue(row.waitForExistence(timeout: 5))
        row.tap()
        assertDetail()

        let start = app.coordinate(withNormalizedOffset: CGVector(dx: 0.005, dy: 0.48))
        let short = app.coordinate(withNormalizedOffset: CGVector(dx: 0.18, dy: 0.48))
        start.press(forDuration: 0.1, thenDragTo: short, withVelocity: .slow, thenHoldForDuration: 0.4)
        assertDetail()
        let end = app.coordinate(withNormalizedOffset: CGVector(dx: 0.91, dy: 0.48))
        start.press(forDuration: 0.1, thenDragTo: end)
        assertRoot(0)

        tabs.element(boundBy: last).tap()
        assertRoot(last)
        app.cells.element(boundBy: @@ABOUT_ROW@@).tap()
        assertDetail()
        app.navigationBars.buttons.firstMatch.tap()
        assertRoot(last)
        first.tap()
        assertRoot(0)
    }
}
