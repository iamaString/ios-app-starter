#import <Foundation/Foundation.h>

@interface HTTPClient : NSObject
+ (void)get:(NSURL *)url completion:(void (^)(NSData *data, NSError *error))completion;
@end
