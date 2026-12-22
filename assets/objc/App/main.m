#import <UIKit/UIKit.h>
#import "RootTabController.h"
@@BRIDGE@@

@interface SceneDelegate : UIResponder <UIWindowSceneDelegate>
@property (nonatomic, strong) UIWindow *window;
@end

@interface AppDelegate : UIResponder <UIApplicationDelegate>
@end

@implementation AppDelegate
- (BOOL)application:(UIApplication *)application didFinishLaunchingWithOptions:(NSDictionary *)options {
@@KEYBOARD@@
    return YES;
}

- (UISceneConfiguration *)application:(UIApplication *)application
      configurationForConnectingSceneSession:(UISceneSession *)session
      options:(UISceneConnectionOptions *)connectionOptions {
    UISceneConfiguration *config = [[UISceneConfiguration alloc] initWithName:@"Main" sessionRole:session.role];
    config.delegateClass = SceneDelegate.class;
    return config;
}
@end

@implementation SceneDelegate
- (void)scene:(UIScene *)scene willConnectToSession:(UISceneSession *)session
      options:(UISceneConnectionOptions *)connectionOptions {
    if (![scene isKindOfClass:UIWindowScene.class]) return;
    self.window = [[UIWindow alloc] initWithWindowScene:(UIWindowScene *)scene];
    self.window.tintColor = UIColor.systemIndigoColor;
    self.window.overrideUserInterfaceStyle = CurrentStyle();
    self.window.rootViewController = [RootTabController new];
    [self.window makeKeyAndVisible];
}
@end

int main(int argc, char *argv[]) {
    @autoreleasepool {
        return UIApplicationMain(argc, argv, nil, NSStringFromClass(AppDelegate.class));
    }
}
