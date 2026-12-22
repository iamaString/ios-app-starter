import UIKit

// Only participate when crossing the root boundary in one navigation stack.
extension UIViewController {
    func transitionTabBar(hidden: Bool, animated: Bool) {
        guard let navigation = navigationController,
              let tabs = tabBarController,
              let coordinator = navigation.transitionCoordinator,
              let root = navigation.viewControllers.first,
              coordinator.viewController(forKey: hidden ? .from : .to) === root,
              coordinator.viewController(forKey: hidden ? .to : .from)?.navigationController === navigation
        else { return }

        let bar = tabs.tabBar
        // Respect Reduce Motion by fading without vertical translation.
        let offset = UIAccessibility.isReduceMotionEnabled ? 0 : bar.bounds.height * 0.6
        func apply(_ hidden: Bool) {
            bar.transform = CGAffineTransform(translationX: 0, y: hidden ? offset : 0)
            bar.alpha = hidden ? 0 : 1
        }

        func finish(_ hidden: Bool) {
            apply(hidden)
            bar.isUserInteractionEnabled = !hidden
            bar.accessibilityElementsHidden = hidden
        }

        // Animate in the shared container so interactive cancellation reverses with the page.
        bar.isUserInteractionEnabled = false
        let queued = animated && coordinator.animateAlongsideTransition(in: tabs.view, animation: { _ in
            apply(hidden)
        }, completion: { context in
            finish(context.isCancelled ? !hidden : hidden)
        })
        if !queued { finish(hidden) }
    }
}
