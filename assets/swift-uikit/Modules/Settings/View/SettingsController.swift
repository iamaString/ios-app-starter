import UIKit

final class SettingsController: RootPage {
    init() {
        super.init(style: .insetGrouped)
        title = localized("settings")
    }

    required init?(coder: NSCoder) { fatalError("No storyboard") }

    override func tableView(_ tableView: UITableView, numberOfRowsInSection section: Int) -> Int {
        AppConfig.selectable ? 2 : 1
    }

    override func tableView(_ tableView: UITableView, cellForRowAt indexPath: IndexPath) -> UITableViewCell {
        let cell = UITableViewCell(style: .value1, reuseIdentifier: nil)
        let key = indexPath.row == 0 && AppConfig.selectable ? "appearance" : "about"
        var content = cell.defaultContentConfiguration()
        content.text = localized(key)
        if key == "appearance" {
            content.secondaryText = localized(UserDefaults.standard.string(forKey: AppConfig.appearanceKey) ?? "system")
        }
        cell.contentConfiguration = content
        cell.accessoryType = .disclosureIndicator
        return cell
    }

    override func tableView(_ tableView: UITableView, didSelectRowAt indexPath: IndexPath) {
        guard indexPath.row == 0 && AppConfig.selectable else { return showEntry("about") }
        tableView.deselectRow(at: indexPath, animated: true)
        let menu = UIAlertController(title: localized("appearance"), message: nil, preferredStyle: .alert)
        for value in AppConfig.choices {
            menu.addAction(UIAlertAction(title: localized(value), style: .default) { [weak self] _ in
                UserDefaults.standard.set(value, forKey: AppConfig.appearanceKey)
                self?.view.window?.overrideUserInterfaceStyle = AppConfig.style(value)
                self?.tableView.reloadData()
            })
        }
        menu.addAction(UIAlertAction(title: localized("cancel"), style: .cancel))
        present(menu, animated: true)
    }
}
