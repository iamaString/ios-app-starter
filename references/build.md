# 工程配置与验证

## 输入约定

为用户创建工程前，先完成[分步向导](interview.md)的问答和最终确认。仅按用户明确授权的范围免问。此后再参考 [example.json](example.json) 的结构，在技能目录外写入本项目配置。不要把示例编号、文案或个人信息带入其他项目。Python 3.9 或更高版本即可生成，构建需要 macOS、可用的 Xcode 和合适的 iOS Simulator。语言和部署版本必须由当前 SDK 支持。

| 字段 | 值与用途 |
| --- | --- |
| project_name | 内部英文名，字母开头，最多 48 个字母或数字。避开 Swift 模块名、依赖名及 StarterUITests。生成同名 target 和共享 scheme |
| bundle_id | 反向域名形式，英文、数字、连字符和点。确认已有项目和开发者后台是否冲突，脚本只检查语法 |
| stack | swiftui、swift-uikit、objc |
| pods / keyboard / alamofire | 独立 JSON 布尔值。后两项为 true 时 pods 必须为 true |
| documents / document_language | 数组可为空，选项为 privacy 和 terms。有文档时指定 zh-Hans 或 en |
| operator / contact / data_notes / terms_notes | 可选的纯文本。只记录用户愿意公开且已核实的运营主体、联系方式、实际信息处理、服务与收费说明 |
| languages | 有序语言代码列表，如 zh-Hans、en、ja、pt-BR。首项为开发语言。资源逐一匹配 |
| appearance / devices | selectable、system、light、dark 和 iphone、universal |
| minimum_ios | 字符串，如 17.0 或 18.0。内置支持 17、18、26、27 系列，先核实实际 SDK |
| icons | 1 至 4 个与最低系统兼容的 SF Symbols 名称。末尾自动添加设置 |
| content | 每种语言一组 name、about、tabs。每个 tab 含 title 和非空 items，每项为两个字符串组成的数组，依次为标题和详细内容。各语言顺序和长度一致 |

简中、英文已内置设置文案。其他语言为该语言的 content 对象加一组 labels，所有键均必填。例如日文如下。

```json
{"settings":"設定","appearance":"外観","system":"システム","light":"ライト","dark":"ダーク","about":"このアプリについて","cancel":"キャンセル"}
```

如用户没有提供上述语言的文档摘要，先将用途翻译为文档语言，再核对文档。文档模板含待确认项，按实际业务更新，删除与最终产品不符的示例描述。

## 生成与构建

对真实项目在临时目录写入专属 JSON。下列命令只用于试运行，自技能根目录执行，输出必须为不存在的新目录。生成器不联网，不执行 Podfile，不改写已有目录。

```sh
python3 -B scripts/generate.py references/example.json --check
python3 -B scripts/generate.py references/example.json --output ../LeafLog
cd ../LeafLog
xcodebuild -project LeafLog.xcodeproj -scheme LeafLog -destination 'generic/platform=iOS Simulator' -configuration Debug build
xcrun simctl list devices available
```

按实际项目名替换 LeafLog。确认本机可用的具体 iPhone 模拟器 ID 后，运行以下测试。不要把示例变量直接传作设备编号。

```sh
xcodebuild -project LeafLog.xcodeproj -scheme LeafLog -destination "platform=iOS Simulator,id=$SIMULATOR_UDID" -parallel-testing-enabled NO test
```

- 有 Podfile 时先在生成目录执行 `pod install`。用 `-workspace LeafLog.xcworkspace` 替换上述 `-project LeafLog.xcodeproj`。保留 Podfile.lock。不要用 pod update 代替首次安装。仅选择管理器时可以保留空的 target。
- Debug 仅构建当前架构。所附 Podfile 将依赖的过旧部署目标提升到应用基线，保留更高要求。网络受限、未安装 CocoaPods 或缺少 SDK 时，报告具体失败位置，保留选择和可复现命令。
- [IQKeyboardManagerSwift](https://github.com/hackiftekhar/IQKeyboardManager) 集中在 ThirdParty 初始化，SwiftUI 关闭自动避让，UIKit 启用自动避让。两者启用点击空白收键盘。新建输入页要测试焦点切换和输入框是否被遮挡。
- [Alamofire](https://github.com/Alamofire/Alamofire) 使用独立 HTTPClient。未选择时为 URLSession。示例只提供 HTTPS GET 与状态码检查，默认不发请求。真实接口再补认证、超时、错误反馈和离线处理。OC 选用 Swift 库时在 .m 引入生成的“工程名-Swift.h”，调用公开桥接类。未选库时应用 target 为纯 OC。
- Sources/App 是生命周期入口，Base 管导航和公共页面，Config 管外观和功能配置，Modules 按业务拆分，Resources 含本地化、Info.plist 和隐私清单。新文件通过 Xcode 加入工程或编辑项目文件的对应 group 和 build phase。生成器使用显式文件引用，复制到目录不会自动参与编译。不要对已修改的工程重新运行生成器。
- 交付前补齐所需图标与品牌资源。真实设备和分发另需开发团队、签名和正式 Bundle ID。没有实际构建就不能声称通过。

## 导航规则

底栏状态由当前标签的根页面管理。SwiftUI 用 TabView，每个标签各自持有 NavigationStack，观察器只挂在根页面背景，保留导航标题、搜索和滚动位置。UIKit 用 UITabBarController 和每标签一个 UINavigationController。所有根页面继承 RootPage，覆盖生命周期必须调用 super。

- 只处理同一导航栈跨根页面的 push 和 pop。详情进下一层不重复播放。切换标签、弹窗和关闭弹窗不修改底栏。
- 复用转场协调器，在共同容器中执行淡出和下移，位移为底栏高度的 60%。开启减弱动态效果时仅改变透明度。返回时反向，取消时按 isCancelled 恢复原状态，同时恢复交互与无障碍可见性。
- 不叠加 SwiftUI 的 tabBar 隐藏修饰符、hidesBottomBarWhenPushed、固定时长延迟、全局 appearance 修改或替换系统返回手势代理。自定义非动画跳转、跨标签深链、横屏及 iPad 自适应导航要单独测试。
- 自带 UI 测试按首个列表项和设置中的“关于”定位。换成业务页时保留测试意图并改用稳定的 accessibilityIdentifier，验证短滑取消仍停留详情，长滑完成恢复标签，按钮返回可立即切换标签。人工再检查快速连点、深层返回、减弱动态效果、字体放大、深浅色、多语言截断与新功能。

## 隐私与交付

[Apple 的必需原因 API 说明](https://developer.apple.com/documentation/bundleresources/app-privacy-configuration/nsprivacyaccessedapitypes/nsprivacyaccessedapitypereasons) 是复核入口。起始清单针对本应用本地偏好使用 UserDefaults 的情形注明 CA92.1。新增文件操作、SDK、诊断或服务器后，核实所有清单、权限用途、实际数据去向与保留时间。不能凭依赖名推断收集行为。对照实际成品改写 Docs/PrivacyPolicy.md 和 Docs/TermsOfUse.md。未知运营信息保留明确标记，向用户列明待确认项。发布前按实际地区和产品审阅。
