# iOS App Starter

**iOS App Starter 是专门用来创建原生 iOS App 的 Codex Skill**。说出你的想法，它会逐项解释开发选项，帮你起名、搭建 Xcode 工程，再引导你在模拟器里运行第一版。

A Codex skill for building native iOS apps with SwiftUI, Swift + UIKit or Objective-C + UIKit. [English quick start](#english-quick-start)

[下载 Skill ZIP](https://github.com/iamaString/ios-app-starter/archive/refs/heads/main.zip) · [分步问答](references/interview.md) · [工程与测试](references/build.md) · [Apache 2.0](LICENSE)

## 从一句话开始

安装后，在 Codex 新会话中输入这句话就可以开始。

> 我想做一个iOS App

也可以直接告诉它目标用户和第一版要做的事。

> 我想做一个给阳台种花的人用的 iOS App。首页能查植物养护方法，支持中英文和深色模式。开发方式请帮我推荐。

向导会根据用途推荐名字，一次问一个问题。比如在选择开发方式时，你会看到类似下面的说明。

| 选项 | 什么时候选 |
| --- | --- |
| Swift + SwiftUI | 第一次做 iOS App，可以从这里开始，适合快速搭建原生页面 |
| Swift + UIKit | 想细致控制列表、布局、手势和页面切换 |
| Objective-C + UIKit | 团队习惯用 OC，或有现成的 OC 代码需要复用 |

支持交互式提问的客户端会显示可点击的选项，其他客户端会显示编号列表。你可以自由填写、一次给出多项答案或返回修改。如果没有自动触发，用 `$ios-app-starter 我想做一个iOS App` 指定这个 Skill。

默认每次只问一项，答完后会汇总给你确认。“直接创建 App”也会进入向导。只有你明确要求跳过或委托代选时，才会省略相应问题。

- “技术栈请推荐”会先给建议，等你选定。
- “技术栈不用问，其他逐项问我”只允许代选技术栈。
- “其余都按推荐”会填好剩余选项，等你确认后生成。
- “跳过所有提问，直接生成”会同时省去最后确认，前提是用途明确、配置可用且目录无冲突。

## 安装到 Codex

**下载 ZIP 安装**

1. [下载项目](https://github.com/iamaString/ios-app-starter/archive/refs/heads/main.zip)并解压，把解压后的文件夹改名为 `ios-app-starter`。
2. 在 Finder 中按 `Command + Shift + G`，前往 `~/.agents/skills/`。目录不存在时可用下方终端命令安装。
3. 放入整个文件夹，确认能直接找到 `~/.agents/skills/ios-app-starter/SKILL.md`。打开一个新的 Codex 会话。

**使用终端安装**

```sh
mkdir -p "$HOME/.agents/skills"
git clone https://github.com/iamaString/ios-app-starter.git "$HOME/.agents/skills/ios-app-starter"
```

已经安装过的用户请先检查原目录，避免覆盖自己的修改。更多安装方式见 [Codex Skills 文档](https://developers.openai.com/codex/skills/)。

## 你会得到什么

| 向导中的选择 | 对应的工程内容 |
| --- | --- |
| 应用名称与 Bundle ID | 可本地化的显示名、独立的英文工程名和应用标识。试用编号在正式签名前需要核对 |
| 首页与导航 | 1 至 4 个业务标签和设置页。每个标签独立导航，进入详情时底栏平滑隐藏，侧滑取消时恢复原状态 |
| 外观与语言 | 跟随系统、手动切换或固定外观。提供简中和英文设置文案，其他语言可按需求补齐 |
| 设备与系统 | iPhone 或 iPhone 与 iPad 通用工程，模板从 iOS 17 起支持 |
| 网络与键盘 | 可直接用系统能力。选择 CocoaPods 后可分别加入 IQKeyboardManagerSwift 和 Alamofire |
| 隐私政策与用户协议 | 可分别生成 Markdown 初稿，未确认的运营与数据处理信息会标记出来 |
| 导航测试 | 覆盖进入详情、短滑取消、长滑返回和切换标签，支持“减弱动态效果” |

选用 Objective-C 且不加入 Swift 库时，应用和界面测试都使用 OC。选择 Swift 库会生成相应的桥接代码。

## 先跑一个示例

仓库附带一个名为“叶间”的植物养护示例，包含植物、养护、设置三个标签。你可以查看[示例配置](references/example.json)，也可以让 Codex 直接帮你运行。

生成文件需要 Python 3.9 或更高版本，只用标准库。构建和运行需要 Mac、Xcode 及兼容的 iOS 模拟器。如果选择用 CocoaPods 管理依赖，还需要安装 CocoaPods。

在仓库根目录运行以下命令，输出目录应为尚不存在的新目录。

```sh
python3 -B scripts/generate.py references/example.json --check
python3 -B scripts/generate.py references/example.json --output ../LeafLog
open ../LeafLog/LeafLog.xcodeproj
```

在 Xcode 里选一台 iPhone 模拟器，按 `Command + R` 运行，按 `Command + U` 测试。使用 CocoaPods 的项目先在工程目录执行 `pod install`，随后打开 `.xcworkspace`。

生成器负责创建可运行的基础工程。具体业务功能由 Codex 根据需求继续实现。发布前还需完成图标、签名、真机测试，并对照实际功能复核隐私清单和协议文档。

## English quick start

Install the full repository in `~/.agents/skills/ios-app-starter` using the Git command above. Start a new Codex session and type **I want to make an iOS app**. To invoke the skill explicitly, use the following prompt.

> $ios-app-starter Build an iPhone app for balcony gardeners. Let me browse plant care tips in English and Chinese, with a choice of light or dark mode.

The assistant asks one question at a time about naming, the UI framework, Bundle ID and other setup choices. It waits for each reply and confirms the summary before generating files. “Build it now” still starts the interview. To delegate a choice, say “Choose the UI framework for me.” To skip the entire interview and final confirmation, say “Skip all questions and generate the project using recommended settings.” The generator writes a new Xcode project and refuses to overwrite existing directories.

Python 3.9+ is enough to generate files. Use macOS and Xcode to build and run the app. CocoaPods is optional. Run `python3 -B scripts/smoke_test.py` to check the generator offline. The [example configuration](references/example.json) and [build guide](references/build.md) cover customization and simulator tests.

## License

Released under the [Apache License 2.0](LICENSE). Third-party libraries retain their respective licenses.
