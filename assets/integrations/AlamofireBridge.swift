import Foundation
import Alamofire

@objc public final class HTTPClient: NSObject {
    @objc(get:completion:)
    public static func get(_ url: URL, completion: @escaping (Data?, NSError?) -> Void) {
        guard url.scheme?.lowercased() == "https" else {
            completion(nil, URLError(.unsupportedURL) as NSError)
            return
        }
        AF.request(url).validate(statusCode: 200..<300).responseData { response in
            switch response.result {
            case .success(let data): completion(data, nil)
            case .failure(let error): completion(nil, error as NSError)
            }
        }
    }
}
