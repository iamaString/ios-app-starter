#import "FeatureController.h"

@interface FeatureController ()
@property (nonatomic) NSUInteger index;
@end

@implementation FeatureController
- (instancetype)initWithIndex:(NSUInteger)index {
    self = [super initWithStyle:UITableViewStyleInsetGrouped];
    if (self) _index = index;
    return self;
}

- (NSString *)keyAt:(NSIndexPath *)path {
    return [NSString stringWithFormat:@"tab.%lu.item.%ld", (unsigned long)self.index, (long)path.row];
}

- (NSInteger)tableView:(UITableView *)tableView numberOfRowsInSection:(NSInteger)section {
    return ItemCounts()[self.index].integerValue;
}

- (UITableViewCell *)tableView:(UITableView *)tableView cellForRowAtIndexPath:(NSIndexPath *)path {
    UITableViewCell *cell = [[UITableViewCell alloc] initWithStyle:UITableViewCellStyleDefault reuseIdentifier:nil];
    UIListContentConfiguration *content = cell.defaultContentConfiguration;
    content.text = Localized([self keyAt:path]);
    content.image = [UIImage systemImageNamed:TabIcons()[self.index]];
    cell.contentConfiguration = content;
    cell.accessoryType = UITableViewCellAccessoryDisclosureIndicator;
    return cell;
}

- (void)tableView:(UITableView *)tableView didSelectRowAtIndexPath:(NSIndexPath *)path {
    [self showEntry:[self keyAt:path]];
}
@end
