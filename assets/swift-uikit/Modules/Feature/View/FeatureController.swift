import UIKit

final class FeatureController: RootPage {
    let feature: Feature
    override var symbol: String { feature.symbol }

    init(feature: Feature) {
        self.feature = feature
        super.init(style: .insetGrouped)
        title = feature.title
    }

    required init?(coder: NSCoder) { fatalError("No storyboard") }

    override func tableView(_ tableView: UITableView, numberOfRowsInSection section: Int) -> Int {
        feature.count
    }

    override func tableView(_ tableView: UITableView, cellForRowAt indexPath: IndexPath) -> UITableViewCell {
        let cell = UITableViewCell()
        var content = cell.defaultContentConfiguration()
        content.text = localized(feature.keys[indexPath.row])
        content.image = UIImage(systemName: symbol)
        cell.contentConfiguration = content
        cell.accessoryType = .disclosureIndicator
        return cell
    }

    override func tableView(_ tableView: UITableView, didSelectRowAt indexPath: IndexPath) {
        showEntry(feature.keys[indexPath.row])
    }
}
