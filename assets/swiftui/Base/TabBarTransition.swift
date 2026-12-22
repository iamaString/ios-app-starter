import SwiftUI
import UIKit

struct TabBarTransition: UIViewControllerRepresentable {
    func makeUIViewController(context: Context) -> Observer { Observer() }
    func updateUIViewController(_ controller: Observer, context: Context) {}

    final class Observer: UIViewController {
        override func viewWillAppear(_ animated: Bool) {
            super.viewWillAppear(animated)
            transitionTabBar(hidden: false, animated: animated)
        }

        override func viewWillDisappear(_ animated: Bool) {
            super.viewWillDisappear(animated)
            transitionTabBar(hidden: true, animated: animated)
        }
    }
}
