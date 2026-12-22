import SwiftUI

enum Route: Hashable {
    case entry(String)
    case about
}

@Observable final class AppRouter {
    var selectedTab = 0
}

struct RootTabView: View {
    @State private var router = AppRouter()

    var body: some View {
        TabView(selection: $router.selectedTab) {
            ForEach(AppConfig.features) { feature in
                tabRoot(FeatureView(feature: feature))
                    .tabItem { Label(feature.title, systemImage: feature.symbol) }
                    .tag(feature.id)
            }
            tabRoot(SettingsView())
                .tabItem { Label("settings", systemImage: "gearshape") }
                .tag(AppConfig.features.count)
        }
        .tint(.indigo)
        .environment(router)
    }

    private func tabRoot(_ root: some View) -> some View {
        NavigationStack {
            root
                .background { TabBarTransition().allowsHitTesting(false) }
                .navigationDestination(for: Route.self) { route in
                    switch route {
                    case .entry(let key): EntryView(key: key)
                    case .about: EntryView(key: "about")
                    }
                }
        }
    }
}
