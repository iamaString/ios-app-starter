import SwiftUI
import UIKit

final class AppDelegate: NSObject, UIApplicationDelegate {
    func application(_ application: UIApplication,
                     didFinishLaunchingWithOptions options: [UIApplication.LaunchOptionsKey: Any]? = nil) -> Bool {
@@KEYBOARD@@
        return true
    }
}

@main
struct StarterApp: App {
    @UIApplicationDelegateAdaptor(AppDelegate.self) private var delegate
    @AppStorage(AppConfig.appearanceKey) private var mode = "system"

    var body: some Scene {
        WindowGroup {
            RootTabView()
                .preferredColorScheme(ColorScheme(AppConfig.style(mode)))
        }
    }
}
