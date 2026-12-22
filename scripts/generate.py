#!/usr/bin/env python3
"""Generate an isolated native iOS starter from a validated JSON brief."""
import argparse
import json
import os
from pathlib import Path
import plistlib
import re
import shutil
import sys
import tempfile

from config import LABELS, load, require
from documents import write_documents
from xcode import write_project

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def template(src, dst, **fields):
    text = src.read_text(encoding="utf-8")
    result = re.sub(r"@@([A-Z_]+)@@", lambda m: fields[m[1]], text)
    write(dst, result)


def integrations(root, c):
    sources = root / "Sources"
    files = ASSETS / "integrations"
    objc = c["stack"] == "objc"
    if c["pods"]:
        lines = ["platform :ios, '" + c["minimum_ios"] + "'", "use_frameworks! :linkage => :static", "",
                 "target '" + c["project_name"] + "' do"]
        if c["keyboard"]:
            lines.append("  pod 'IQKeyboardManagerSwift', '~> 8.0'")
            template(files / "KeyboardSetup.swift", sources / "ThirdParty/KeyboardSetup.swift",
                     AVOIDANCE="false" if c["stack"] == "swiftui" else "true")
        if c["alamofire"]:
            lines.append("  pod 'Alamofire', '~> 5.10'")
        lines.extend(["end", "",
                      "post_install do |installer|",
                      "  floor = Gem::Version.new('" + c["minimum_ios"] + "')",
                      "  installer.pods_project.targets.each do |target|",
                      "    target.build_configurations.each do |config|",
                      "      key = 'IPHONEOS_DEPLOYMENT_TARGET'",
                      "      value = config.build_settings[key]",
                      "      if value && Gem::Version.correct?(value) && Gem::Version.new(value) < floor",
                      "        config.build_settings[key] = floor.to_s",
                      "      end",
                      "    end",
                      "  end",
                      "end"])
        write(root / "Podfile", "\n".join(lines))
    network = sources / "Networking"
    if objc and not c["alamofire"]:
        for name in ("HTTPClient.h", "HTTPClient.m"):
            template(files / name, network / name)
    else:
        name = "AlamofireBridge.swift" if objc else ("Alamofire.swift.txt" if c["alamofire"] else "URLSession.swift.txt")
        template(files / name, network / "HTTPClient.swift")


def sources(root, c):
    objc = c["stack"] == "objc"
    tabs = c["content"][c["languages"][0]]["tabs"]
    counts = [len(tab["items"]) for tab in tabs]
    fields = dict(
        MODE=c["appearance"],
        FEATURES=",\n".join(f'        Feature(id: {i}, symbol: "{icon}", count: {counts[i]})'
                            for i, icon in enumerate(c["icons"])),
        ICONS=", ".join('@"' + icon + '"' for icon in c["icons"]),
        COUNTS=", ".join("@" + str(n) for n in counts),
        KEYBOARD=("    [KeyboardSetup configure];" if objc else "        KeyboardSetup.configure()")
                 if c["keyboard"] else "",
        BRIDGE=('#import "' + c["project_name"] + '-Swift.h"') if c["keyboard"] or c["alamofire"] else "")
    for stack in (["objc"] if objc else ["swift", c["stack"]]):
        folder = ASSETS / stack
        for src in sorted(folder.rglob("*")):
            if src.suffix in (".m", ".h", ".swift"):
                template(src, root / "Sources" / src.relative_to(folder), **fields)
    test = "NavigationUITests.m" if objc else "NavigationUITests.swift"
    template(ASSETS / "tests" / test, root / "StarterUITests" / test,
             ABOUT_ROW="1" if c["appearance"] == "selectable" else "0")
    integrations(root, c)


def strings(values):
    def quote(value):
        return json.dumps(value, ensure_ascii=False)
    return "\n".join(f"{quote(k)} = {quote(v)};" for k, v in values.items())


def resources(root, c):
    base = root / "Sources/Resources"
    lang = c["languages"][0]
    for code in c["languages"]:
        data = c["content"][code]
        table = dict(data.get("labels", LABELS.get(code)))
        table["about.body"] = data["about"]
        for i, tab in enumerate(data["tabs"]):
            table[f"tab.{i}"] = tab["title"]
            for j, (title, body) in enumerate(tab["items"]):
                table[f"tab.{i}.item.{j}"] = title
                table[f"tab.{i}.item.{j}.body"] = body
        folder = base / (code + ".lproj")
        write(folder / "InfoPlist.strings", strings({"CFBundleDisplayName": data["name"]}))
        write(folder / "Localizable.strings", strings(table))

    orientations = ["UIInterfaceOrientationPortrait", "UIInterfaceOrientationLandscapeLeft",
                    "UIInterfaceOrientationLandscapeRight"]
    info = dict(CFBundleDevelopmentRegion=lang, CFBundleDisplayName=c["content"][lang]["name"],
                CFBundleExecutable="$(EXECUTABLE_NAME)", CFBundleIdentifier="$(PRODUCT_BUNDLE_IDENTIFIER)",
                CFBundleInfoDictionaryVersion="6.0", CFBundleName="$(PRODUCT_NAME)", CFBundlePackageType="APPL",
                CFBundleShortVersionString="$(MARKETING_VERSION)", CFBundleVersion="$(CURRENT_PROJECT_VERSION)",
                LSRequiresIPhoneOS=True, UILaunchScreen={}, UISupportedInterfaceOrientations=orientations)
    if c["devices"] == "universal":
        info["UISupportedInterfaceOrientations~ipad"] = orientations + ["UIInterfaceOrientationPortraitUpsideDown"]
    if c["stack"] != "swiftui":
        delegate = "SceneDelegate" if c["stack"] == "objc" else "$(PRODUCT_MODULE_NAME).SceneDelegate"
        scene = dict(UISceneConfigurationName="Main", UISceneDelegateClassName=delegate)
        info["UIApplicationSceneManifest"] = dict(UIApplicationSupportsMultipleScenes=False,
                                                  UISceneConfigurations={"UIWindowSceneSessionRoleApplication": [scene]})
    (base / "Info.plist").write_bytes(plistlib.dumps(info))
    prefs = dict(NSPrivacyAccessedAPIType="NSPrivacyAccessedAPICategoryUserDefaults",
                 NSPrivacyAccessedAPITypeReasons=["CA92.1"])
    uses_defaults = c["stack"] != "objc" or c["appearance"] == "selectable"
    manifest = dict(NSPrivacyTracking=False, NSPrivacyTrackingDomains=[], NSPrivacyCollectedDataTypes=[],
                    NSPrivacyAccessedAPITypes=[prefs] if uses_defaults else [])
    (base / "PrivacyInfo.xcprivacy").write_bytes(plistlib.dumps(manifest))


def generate(c, destination):
    destination = destination.expanduser().absolute()
    require(not os.path.lexists(destination), f"Destination already exists: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent, prefix=".ios-starter-") as directory:
        stage = Path(directory)
        sources(stage, c)
        resources(stage, c)
        write_documents(stage, c)
        write_project(stage, c)
        write(stage / ".gitignore", "DerivedData/\nbuild/\nPods/\nxcuserdata/\n*.xcuserstate\n.DS_Store\n*.xcresult\n")
        # Claim a fresh directory exclusively. Never merge generated files with an existing project.
        destination.mkdir()
        for file in stage.iterdir():
            file.rename(destination / file.name)
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true")
    group.add_argument("--output", type=Path, help="New project folder. Must not exist.")
    args = parser.parse_args()
    try:
        c = load(args.config)
        if args.check:
            print("Valid brief")
            return
        target = generate(c, args.output)
        print("Created", target)
        if c["pods"]:
            print("Run pod install in the new folder, then open", c["project_name"] + ".xcworkspace")
        else:
            print("Open", c["project_name"] + ".xcodeproj")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    if sys.version_info < (3, 9):
        raise SystemExit("Use Python 3.9 or newer")
    main()
