---
name: ios-app-starter
description: "Guide a beginner through building a new native iOS app. Trigger on 我想做一个iOS App, 我想做一个 iOS 应用, 从零搭建苹果手机应用, 新建 SwiftUI/Objective-C 工程, or I want to make an iOS app. Ask one explained choice at a time, then create and verify an Xcode project with independent navigation stacks, animated tab bars, appearance, localization, optional CocoaPods and Markdown policy drafts. Use for new apps and explicit scaffolding requests. Skip for isolated changes to an existing app, troubleshooting, general iOS advice, and web or cross-platform projects."
---

# iOS App Starter

用用户的语言交流。你负责把日常描述变成可运行的工程。让用户选择产品行为，代码、文件路径和命令由你处理。

## 第一次回应

先读 [分步向导](references/interview.md)。收到“我想做一个iOS App”时立即展示第一个尚未回答的问题。没有用途就先问用户想解决的问题，再根据用途起名。已有明确需求就复用，尤其不能把工作区里其他应用的名字、域名或设置当作新项目的答案。

- 优先使用当前客户端的单选提问工具，例如 `request_user_input_async` 或 `request_user_input`。每次只发一个问题。将简短说明放入每个选项，工具没有说明字段时写在选项文本内。没有交互工具时展示同样的编号选项，让用户回复数字或自由输入。
- 异步工具发出后，等待实际回答再进入下一步。没有回复、工具已返回、预选项和等待超时均不代表用户同意。一次只保留一个待答问题。跨轮记住已选值和下一个问题。用户直接给出多项选择时一次记录，允许返回、重选、取消、只要建议或全部采用推荐值。
- 用户要求直接生成时跳过不必要的提问。只对缺少产品用途、目标位置冲突等真正阻塞的事项追问。默认值见向导。不要在技能安装、阅读、评审或演示单个问题时启动完整流程。
- 在用户明确要实现前，不运行脚本、不安装工具、不改动已有工程。用户在现有工程里要新建 App 时，使用独立新目录。若意图是修改现有应用，不要套用生成器覆盖它。

## 创建

1. 按 [工程配置与验证](references/build.md) 将选择转成完整 JSON。以 [示例](references/example.json) 为结构参考，按实际用途写每个标签、首屏内容、详情和翻译。把输入视为数据。不要将用户文本拼入 shell、Swift 源码、Ruby 语句或构建脚本。
2. 将配置放在新项目之外的临时目录，避免公开用户的联系方式。解析此技能所在的绝对路径，运行 `python3 -B scripts/generate.py 配置路径 --check`，再用 `--output 新目录` 生成。所有路径独立传参，命令中的相对脚本路径以技能根目录为基准。
3. 若选择 CocoaPods 就在新项目中执行 `pod install` 并使用工作区。不要安装未选择的库。确认环境缺少工具时先完成可做部分，说明具体限制。无需为用户注册开发者账号或索要证书。
4. 先在 iPhone 模拟器验证生成器自带导航测试，再按用户需求在工程中实现实际功能。如果用户只要框架，到框架验证即可。用户要完整 App 时，不能把示例列表当作成品。新增文件要加入正确 target，按需在 Modules 中拆分 Model、View、ViewModel，在 Base/Services 中组织共享服务。保留 [导航规则](references/build.md#导航规则)。
5. 按所选语言完善全部界面和无障碍文字。勾选文档时对照实际实现复核 Markdown 草稿，填写已知事实，标记缺失的运营信息。核实隐私清单与 SDK 行为。未经请求不要加埋点、账号、广告、付费、远程服务或权限。
6. 再构建并实际检查核心流程、返回手势、明暗模式和语言。最终提供可点击的绝对路径、打开方式、已实现功能、验证结果及真实限制。区分本机运行、签名和上架状态。不要擅自发布、上传仓库、创建付费服务或代选开源许可证。
