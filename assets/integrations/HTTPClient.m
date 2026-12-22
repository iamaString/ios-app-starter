#import "HTTPClient.h"

@implementation HTTPClient
+ (void)get:(NSURL *)url completion:(void (^)(NSData *, NSError *))completion {
    if (![url.scheme.lowercaseString isEqualToString:@"https"]) {
        completion(nil, [NSError errorWithDomain:NSURLErrorDomain code:NSURLErrorUnsupportedURL userInfo:nil]);
        return;
    }
    [[NSURLSession.sharedSession dataTaskWithURL:url completionHandler:^(NSData *data, NSURLResponse *response, NSError *error) {
        NSInteger status = [(NSHTTPURLResponse *)response statusCode];
        NSError *failure = error;
        if (!failure && (status < 200 || status >= 300)) {
            failure = [NSError errorWithDomain:NSURLErrorDomain code:NSURLErrorBadServerResponse userInfo:nil];
        }
        dispatch_async(dispatch_get_main_queue(), ^{ completion(failure ? nil : data, failure); });
    }] resume];
}
@end
