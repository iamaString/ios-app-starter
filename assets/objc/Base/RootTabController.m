#import "RootTabController.h"
#import "FeatureController.h"
#import "SettingsController.h"

@implementation RootTabController
- (void)viewDidLoad {
    [super viewDidLoad];
    NSMutableArray *tabs = [NSMutableArray array];
    NSArray *icons = TabIcons();
    for (NSUInteger index = 0; index <= icons.count; index++) {
        BOOL settings = index == icons.count;
        RootPage *page;
        if (settings) page = [[SettingsController alloc] initWithStyle:UITableViewStyleInsetGrouped];
        else page = [[FeatureController alloc] initWithIndex:index];
        NSString *key = settings ? @"settings" : [NSString stringWithFormat:@"tab.%lu", (unsigned long)index];
        page.title = Localized(key);
        UINavigationController *nav = [[UINavigationController alloc] initWithRootViewController:page];
        nav.navigationBar.prefersLargeTitles = YES;
        UIImage *icon = [UIImage systemImageNamed:settings ? @"gearshape" : icons[index]];
        nav.tabBarItem = [[UITabBarItem alloc] initWithTitle:page.title image:icon tag:index];
        [tabs addObject:nav];
    }
    self.viewControllers = tabs;
}
@end

@implementation RootPage
- (void)viewWillAppear:(BOOL)animated {
    [super viewWillAppear:animated];
    [self transitionTabBar:NO animated:animated];
}

- (void)viewWillDisappear:(BOOL)animated {
    [super viewWillDisappear:animated];
    [self transitionTabBar:YES animated:animated];
}

- (void)transitionTabBar:(BOOL)hidden animated:(BOOL)animated {
    UINavigationController *nav = self.navigationController;
    UITabBarController *tabs = self.tabBarController;
    id<UIViewControllerTransitionCoordinator> coordinator = nav.transitionCoordinator;
    UIViewController *from = [coordinator viewControllerForKey:UITransitionContextFromViewControllerKey];
    UIViewController *to = [coordinator viewControllerForKey:UITransitionContextToViewControllerKey];
    if (!tabs || !nav || !coordinator || (hidden ? from : to) != nav.viewControllers.firstObject ||
        (hidden ? to : from).navigationController != nav) return;

    UITabBar *bar = tabs.tabBar;
    CGFloat offset = UIAccessibilityIsReduceMotionEnabled() ? 0 : CGRectGetHeight(bar.bounds) * 0.6;
    void (^apply)(BOOL) = ^(BOOL value) {
        bar.transform = CGAffineTransformMakeTranslation(0, value ? offset : 0);
        bar.alpha = value ? 0 : 1;
    };
    void (^finish)(BOOL) = ^(BOOL value) {
        apply(value);
        bar.userInteractionEnabled = !value;
        bar.accessibilityElementsHidden = value;
    };
    bar.userInteractionEnabled = NO;
    BOOL queued = animated && [coordinator animateAlongsideTransitionInView:tabs.view
        animation:^(id<UIViewControllerTransitionCoordinatorContext> context) {
            apply(hidden);
        } completion:^(id<UIViewControllerTransitionCoordinatorContext> context) {
            finish(context.isCancelled ? !hidden : hidden);
        }];
    if (!queued) finish(hidden);
}

- (void)showEntry:(NSString *)key {
    UIViewController *page = [UIViewController new];
    page.title = Localized(key);
    page.navigationItem.largeTitleDisplayMode = UINavigationItemLargeTitleDisplayModeNever;
    UITextView *text = [UITextView new];
    text.editable = NO;
    text.backgroundColor = UIColor.systemBackgroundColor;
    text.font = [UIFont preferredFontForTextStyle:UIFontTextStyleBody];
    text.adjustsFontForContentSizeCategory = YES;
    text.textContainerInset = UIEdgeInsetsMake(20, 16, 20, 16);
    text.text = Localized([key stringByAppendingString:@".body"]);
    page.view = text;
    [self.navigationController pushViewController:page animated:YES];
}
@end
