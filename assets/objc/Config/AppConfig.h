#import <UIKit/UIKit.h>

static inline NSString *Localized(NSString *key) { return NSLocalizedString(key, nil); }
static inline NSArray<NSString *> *TabIcons(void) { return @[@@ICONS@@]; }
static inline NSArray<NSNumber *> *ItemCounts(void) { return @[@@COUNTS@@]; }
static NSString *const AppearanceKey = @"settings.appearance";
static NSString *const AppearanceMode = @"@@MODE@@";

static inline BOOL CanChooseAppearance(void) {
    return [AppearanceMode isEqualToString:@"selectable"];
}

static inline NSString *CurrentMode(void) {
    if (!CanChooseAppearance()) return AppearanceMode;
    return [NSUserDefaults.standardUserDefaults stringForKey:AppearanceKey] ?: @"system";
}

static inline UIUserInterfaceStyle CurrentStyle(void) {
    NSString *mode = CurrentMode();
    if ([mode isEqualToString:@"dark"]) return UIUserInterfaceStyleDark;
    if ([mode isEqualToString:@"light"]) return UIUserInterfaceStyleLight;
    return UIUserInterfaceStyleUnspecified;
}
