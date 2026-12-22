import SwiftUI

struct SettingsView: View {
    @AppStorage(AppConfig.appearanceKey) private var mode = "system"

    var body: some View {
        Form {
            if AppConfig.selectable {
                Picker("appearance", selection: $mode) {
                    ForEach(AppConfig.choices, id: \.self) { option in
                        Text(verbatim: localized(option)).tag(option)
                    }
                }
                .pickerStyle(.navigationLink)
            }
            NavigationLink("about", value: Route.about)
        }
        .navigationTitle("settings")
    }
}
