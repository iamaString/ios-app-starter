#import <XCTest/XCTest.h>

// iPhone in portrait. Update the row selectors when replacing the example pages.
@interface NavigationUITests : XCTestCase
@property (nonatomic, strong) XCUIApplication *app;
@end

@implementation NavigationUITests
- (void)setUp {
    [super setUp];
    self.continueAfterFailure = NO;
    self.app = [XCUIApplication new];
}

- (void)assertRootAtIndex:(NSUInteger)index {
    XCUIElement *button = [self.app.tabBars.buttons elementBoundByIndex:index];
    XCTAssertTrue([button waitForExistenceWithTimeout:5]);
    XCTAssertTrue(button.isSelected);
    XCTAssertTrue(button.isHittable);
}

- (void)assertDetail {
    XCTAssertTrue([self.app.navigationBars.buttons.firstMatch waitForExistenceWithTimeout:5]);
    XCUIElement *first = [self.app.tabBars.buttons elementBoundByIndex:0];
    XCTAssertFalse(first.exists && first.isHittable);
}

- (void)testNavigation {
    XCUIApplication *app = self.app;
    [app launch];
    [self assertRootAtIndex:0];
    NSUInteger count = app.tabBars.buttons.count;
    XCTAssertGreaterThan(count, 1u);
    XCTAssertTrue([app.cells.firstMatch waitForExistenceWithTimeout:5]);
    [app.cells.firstMatch tap];
    [self assertDetail];
    XCUICoordinate *start = [app coordinateWithNormalizedOffset:CGVectorMake(0.005, 0.48)];
    XCUICoordinate *shortDrag = [app coordinateWithNormalizedOffset:CGVectorMake(0.18, 0.48)];
    [start pressForDuration:0.1 thenDragToCoordinate:shortDrag
               withVelocity:XCUIGestureVelocitySlow thenHoldForDuration:0.4];
    [self assertDetail];
    [start pressForDuration:0.1 thenDragToCoordinate:[app coordinateWithNormalizedOffset:CGVectorMake(0.91, 0.48)]];
    [self assertRootAtIndex:0];
    [[app.tabBars.buttons elementBoundByIndex:count - 1] tap];
    [self assertRootAtIndex:count - 1];
    [[app.cells elementBoundByIndex:@@ABOUT_ROW@@] tap];
    [self assertDetail];
    [app.navigationBars.buttons.firstMatch tap];
    [self assertRootAtIndex:count - 1];
    [[app.tabBars.buttons elementBoundByIndex:0] tap];
    [self assertRootAtIndex:0];
}
@end
