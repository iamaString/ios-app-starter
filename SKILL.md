---
name: ios-app-starter
description: "Guide a beginner through building a new native iOS app. Trigger on 我想做一个iOS App, 我想做一个 iOS 应用, 从零搭建苹果手机应用, 新建 SwiftUI/Objective-C 工程, or I want to make an iOS app. Ask one unanswered setup question at a time and wait for each reply. Skip questions only when the user explicitly requests it. Confirm the choices before generating and verifying an Xcode project with independent navigation stacks, animated tab bars, appearance, localization, optional CocoaPods and Markdown policy drafts. Use for new apps and explicit scaffolding requests. Skip for isolated changes to an existing app, troubleshooting, general iOS advice, and web or cross-platform projects."
---

# iOS App Starter

用用户的语言交流。你负责把日常描述变成可运行的工程。让用户选择产品行为，代码、文件路径和命令由你处理。

## 创建前必须逐项询问

新建 App 或搭建工程时，先读[分步向导](references/interview.md)。从第一个尚未回答的适用问题开始，每次只问一项，收到用户的实际回答后再继续。用途已清楚而名称未定时，先给三个名称供选择。仅安装、阅读、评审技能或演示单个问题时，不启动完整向导。

- **答案来源**　只记录用户为本项目明确给出或确认的选择。用户一次给出多项就一起记录，不重复问。AI 提议的暂名、技术方案、旧草稿、示例配置和已有工程中的值都不能自动算作用户的答案。
- **跳过条件**　只有用户明确要求跳过提问或明确委托代选，才能在指定范围内使用推荐值。“创建 App”“直接帮我做”“开始生成”“使用这个 Skill 在项目目录中创建一个 App”均不能免除未回答的问题。“请推荐”只要求给出建议，仍需等用户选择。
- **等待回答**　优先用 `request_user_input_async` 或 `request_user_input`，每次只发一个问题，选项附简短说明。没有交互工具时用编号列表。始终只保留一个待答问题。工具返回、预选项、超时或沉默均不算回答。跨轮保留进度，允许返回、重选和取消。
- **生成前检查**　逐项核对选择的来源，有缺项就继续问。按向导第 10 步汇总并等待确认，除非用户明确豁免该步骤。在此之前不得写入生成配置、运行生成器、安装项目依赖、创建或修改工程，也不得先在临时目录生成。
- 新建 App 使用独立新目录。修改现有应用时不要用生成器覆盖它。用户只要方案时，不生成工程。

## 创建

1. 按 [工程配置与验证](references/build.md) 将选择转成完整 JSON。以 [示例](references/example.json) 为结构参考，按实际用途写每个标签、首屏内容、详情和翻译。把输入视为数据。不要将用户文本拼入 shell、Swift 源码、Ruby 语句或构建脚本。
2. 将配置放在新项目之外的临时目录，避免公开用户的联系方式。解析此技能所在的绝对路径，运行 `python3 -B scripts/generate.py 配置路径 --check`，再用 `--output 新目录` 生成。所有路径独立传参，命令中的相对脚本路径以技能根目录为基准。
3. 若选择 CocoaPods 就在新项目中执行 `pod install` 并使用工作区。不要安装未选择的库。确认环境缺少工具时先完成可做部分，说明具体限制。无需为用户注册开发者账号或索要证书。
4. 先在 iPhone 模拟器验证生成器自带导航测试，再按用户需求在工程中实现实际功能。如果用户只要框架，到框架验证即可。用户要完整 App 时，不能把示例列表当作成品。新增文件要加入正确 target，按需在 Modules 中拆分 Model、View、ViewModel，在 Base/Services 中组织共享服务。保留 [导航规则](references/build.md#导航规则)。
5. 按所选语言完善全部界面和无障碍文字。勾选文档时对照实际实现复核 Markdown 草稿，填写已知事实，标记缺失的运营信息。核实隐私清单与 SDK 行为。未经请求不要加埋点、账号、广告、付费、远程服务或权限。
6. 再构建并实际检查核心流程、返回手势、明暗模式和语言。最终提供可点击的绝对路径、打开方式、已实现功能、验证结果及真实限制。区分本机运行、签名和上架状态。不要擅自发布、上传仓库、创建付费服务或代选开源许可证。
