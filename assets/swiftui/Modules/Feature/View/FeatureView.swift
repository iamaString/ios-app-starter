import SwiftUI

struct FeatureView: View {
    let feature: Feature

    var body: some View {
        List(feature.keys, id: \.self) { key in
            NavigationLink(value: Route.entry(key)) {
                Label(localized(key), systemImage: feature.symbol)
                    .padding(.vertical, 6)
            }
        }
        .navigationTitle(feature.title)
    }
}

struct EntryView: View {
    let key: String

    var body: some View {
        ScrollView {
            Text(verbatim: localized(key + ".body"))
                .frame(maxWidth: .infinity, alignment: .leading)
                .textSelection(.enabled)
                .padding()
        }
        .navigationTitle(localized(key))
        .navigationBarTitleDisplayMode(.inline)
    }
}
