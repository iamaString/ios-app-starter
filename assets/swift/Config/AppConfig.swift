import UIKit

func localized(_ key: String) -> String {
    NSLocalizedString(key, comment: "")
}

struct Feature: Identifiable {
    let id: Int
    let symbol: String
    let count: Int
    var title: String { localized("tab.\(id)") }
    var keys: [String] { (0..<count).map { "tab.\(id).item.\($0)" } }
}

enum AppConfig {
    static let features: [Feature] = [
@@FEATURES@@
    ]
    static let mode = "@@MODE@@"
    static let appearanceKey = "settings.appearance"
    static let choices = ["system", "light", "dark"]
    static var selectable: Bool { mode == "selectable" }

    static func style(_ stored: String) -> UIUserInterfaceStyle {
        switch selectable ? stored : mode {
        case "light": return .light
        case "dark": return .dark
        default: return .unspecified
        }
    }
}
