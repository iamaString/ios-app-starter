import Foundation
import IQKeyboardManagerSwift

@objc public final class KeyboardSetup: NSObject {
    @MainActor @objc public static func configure() {
        let manager = IQKeyboardManager.shared
        manager.isEnabled = @@AVOIDANCE@@
        manager.resignOnTouchOutside = true
    }
}
