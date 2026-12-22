#import "SettingsController.h"

@implementation SettingsController
- (NSInteger)tableView:(UITableView *)tableView numberOfRowsInSection:(NSInteger)section {
    return CanChooseAppearance() ? 2 : 1;
}

- (UITableViewCell *)tableView:(UITableView *)tableView cellForRowAtIndexPath:(NSIndexPath *)path {
    UITableViewCell *cell = [[UITableViewCell alloc] initWithStyle:UITableViewCellStyleValue1 reuseIdentifier:nil];
    BOOL appearance = CanChooseAppearance() && path.row == 0;
    UIListContentConfiguration *content = cell.defaultContentConfiguration;
    content.text = Localized(appearance ? @"appearance" : @"about");
    if (appearance) content.secondaryText = Localized(CurrentMode());
    cell.contentConfiguration = content;
    cell.accessoryType = UITableViewCellAccessoryDisclosureIndicator;
    return cell;
}

- (void)tableView:(UITableView *)tableView didSelectRowAtIndexPath:(NSIndexPath *)path {
    if (!CanChooseAppearance() || path.row != 0) {
        [self showEntry:@"about"];
        return;
    }
    [tableView deselectRowAtIndexPath:path animated:YES];
    UIAlertController *menu = [UIAlertController alertControllerWithTitle:Localized(@"appearance")
        message:nil preferredStyle:UIAlertControllerStyleAlert];
    __weak typeof(self) weakSelf = self;
    for (NSString *mode in @[@"system", @"light", @"dark"]) {
        [menu addAction:[UIAlertAction actionWithTitle:Localized(mode) style:UIAlertActionStyleDefault
            handler:^(UIAlertAction *action) {
                [NSUserDefaults.standardUserDefaults setObject:mode forKey:AppearanceKey];
                weakSelf.view.window.overrideUserInterfaceStyle = CurrentStyle();
                [weakSelf.tableView reloadData];
            }]];
    }
    [menu addAction:[UIAlertAction actionWithTitle:Localized(@"cancel") style:UIAlertActionStyleCancel handler:nil]];
    [self presentViewController:menu animated:YES completion:nil];
}
@end
