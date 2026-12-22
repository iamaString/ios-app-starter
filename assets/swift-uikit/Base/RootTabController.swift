import UIKit

final class RootTabController: UITabBarController {
    override func viewDidLoad() {
        super.viewDidLoad()
        let pages = AppConfig.features.map { FeatureController(feature: $0) as RootPage }
        viewControllers = (pages + [SettingsController()]).map { page in
            let navigation = UINavigationController(rootViewController: page)
            navigation.navigationBar.prefersLargeTitles = true
            navigation.tabBarItem = UITabBarItem(title: page.title, image: UIImage(systemName: page.symbol), tag: 0)
            return navigation
        }
    }
}

class RootPage: UITableViewController {
    var symbol: String { "gearshape" }

    override func viewWillAppear(_ animated: Bool) {
        super.viewWillAppear(animated)
        transitionTabBar(hidden: false, animated: animated)
    }

    override func viewWillDisappear(_ animated: Bool) {
        super.viewWillDisappear(animated)
        transitionTabBar(hidden: true, animated: animated)
    }

    func showEntry(_ key: String) {
        let page = UIViewController()
        page.title = localized(key)
        page.navigationItem.largeTitleDisplayMode = .never
        let text = UITextView()
        text.isEditable = false
        text.backgroundColor = .systemBackground
        text.font = .preferredFont(forTextStyle: .body)
        text.adjustsFontForContentSizeCategory = true
        text.textContainerInset = UIEdgeInsets(top: 20, left: 16, bottom: 20, right: 16)
        text.text = localized(key + ".body")
        page.view = text
        navigationController?.pushViewController(page, animated: true)
    }
}
