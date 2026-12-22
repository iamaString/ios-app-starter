"""Small, deterministic Xcode project writer. No XcodeGen or Ruby dependency."""
import json
from pathlib import Path
from xml.etree import ElementTree as ET


def encode(value, depth=0):
    # OpenStep keys and values are quoted so punctuation has no special meaning.
    if isinstance(value, dict):
        pad = "\t" * depth
        entries = ["%s\t%s = %s;" % (pad, encode(k), encode(v, depth + 1))
                   for k, v in value.items()]
        return "{\n" + "\n".join(entries) + "\n" + pad + "}"
    if isinstance(value, list):
        return "(" + "".join(encode(item, depth) + ", " for item in value) + ")"
    return json.dumps(str(value), ensure_ascii=False)


class Project:
    def __init__(self):
        self.objects = {}
        self.products = self.add("PBXGroup", children=[], name="Products", sourceTree="<group>")
        self.targets = []

    def add(self, isa, **values):
        key = "%024X" % (len(self.objects) + 1)
        self.objects[key] = dict(isa=isa, **values)
        return key

    def configurations(self, base, project=False):
        configs = []
        for mode in ("Debug", "Release"):
            settings = base.copy()
            if project:
                debug = mode == "Debug"
                settings.update(SWIFT_OPTIMIZATION_LEVEL="-Onone" if debug else "-O",
                                DEBUG_INFORMATION_FORMAT="dwarf" if debug else "dwarf-with-dsym",
                                GCC_OPTIMIZATION_LEVEL="0" if debug else "s",
                                ENABLE_TESTABILITY="YES" if debug else "NO")
                if debug:
                    settings.update(ONLY_ACTIVE_ARCH="YES", SWIFT_ACTIVE_COMPILATION_CONDITIONS="DEBUG $(inherited)",
                                    GCC_PREPROCESSOR_DEFINITIONS=["DEBUG=1", "$(inherited)"])
            configs.append(self.add("XCBuildConfiguration", name=mode, buildSettings=settings))
        return self.add("XCConfigurationList", buildConfigurations=configs,
                        defaultConfigurationIsVisible=0, defaultConfigurationName="Release")

    def group(self, folder, sources, resources):
        children = []
        localized = {}
        for path in sorted(folder.iterdir()):
            if path.name.startswith("."):
                continue
            if path.suffix == ".lproj":
                for item in sorted(path.glob("*.strings")):
                    ref = self.add("PBXFileReference", lastKnownFileType="text.plist.strings",
                                   name=path.stem, path=path.name + "/" + item.name, sourceTree="<group>")
                    localized.setdefault(item.name, []).append(ref)
            elif path.is_dir() and path.suffix != ".xcassets":
                children.append(self.group(path, sources, resources))
            else:
                kind = {".swift": "sourcecode.swift", ".m": "sourcecode.c.objc", ".h": "sourcecode.c.h",
                        ".plist": "text.plist.xml", ".xcprivacy": "text.xml",
                        ".xcassets": "folder.assetcatalog"}.get(path.suffix)
                if not kind:
                    raise ValueError("Unrecognized project file " + str(path))
                ref = self.add("PBXFileReference", lastKnownFileType=kind, path=path.name, sourceTree="<group>")
                children.append(ref)
                if path.suffix in (".m", ".swift"):
                    sources.append(ref)
                elif path.suffix in (".xcprivacy", ".xcassets"):
                    resources.append(ref)
        for name, files in localized.items():
            ref = self.add("PBXVariantGroup", name=name, children=files, sourceTree="<group>")
            children.append(ref)
            resources.append(ref)
        return self.add("PBXGroup", path=folder.name, children=children, sourceTree="<group>")

    def target(self, folder, name, settings, dependencies):
        sources, resources = [], []
        group = self.group(folder, sources, resources)
        phases = []
        for kind, refs in (("Sources", sources), ("Frameworks", []), ("Resources", resources)):
            files = [self.add("PBXBuildFile", fileRef=ref) for ref in refs]
            phases.append(self.add("PBX" + kind + "BuildPhase", buildActionMask=2147483647,
                                   files=files, runOnlyForDeploymentPostprocessing=0))
        product = self.add("PBXFileReference", explicitFileType="wrapper.cfbundle" if dependencies else "wrapper.application",
                           includeInIndex=0, path=name + (".xctest" if dependencies else ".app"),
                           sourceTree="BUILT_PRODUCTS_DIR")
        self.objects[self.products]["children"].append(product)
        kind = "bundle.ui-testing" if dependencies else "application"
        target = self.add("PBXNativeTarget", name=name, productName=name,
                          buildConfigurationList=self.configurations(settings), buildPhases=phases,
                          buildRules=[], dependencies=dependencies, productReference=product,
                          productType="com.apple.product-type." + kind)
        self.targets.append(target)
        return group, target


def scheme(path, name, app, tests):
    def reference(element, test=False):
        ET.SubElement(element, "BuildableReference", BuildableIdentifier="primary",
                      BlueprintIdentifier=tests if test else app, BlueprintName="StarterUITests" if test else name,
                      BuildableName="StarterUITests.xctest" if test else name + ".app",
                      ReferencedContainer="container:" + name + ".xcodeproj")

    root = ET.Element("Scheme", version="1.7")
    build = ET.SubElement(root, "BuildAction", parallelizeBuildables="YES", buildImplicitDependencies="YES")
    entries = ET.SubElement(build, "BuildActionEntries")
    for test in (False, True):
        flag = "NO" if test else "YES"
        reference(ET.SubElement(entries, "BuildActionEntry", buildForTesting="YES", buildForRunning=flag,
                                buildForProfiling=flag, buildForArchiving=flag, buildForAnalyzing=flag), test)
    debug = dict(selectedDebuggerIdentifier="Xcode.DebuggerFoundation.Debugger.LLDB",
                 selectedLauncherIdentifier="Xcode.DebuggerFoundation.Launcher.LLDB")
    action = ET.SubElement(root, "TestAction", buildConfiguration="Debug", **debug)
    reference(ET.SubElement(ET.SubElement(action, "Testables"), "TestableReference", skipped="NO"), True)
    launch = ET.SubElement(root, "LaunchAction", buildConfiguration="Debug", launchStyle="0", **debug)
    profile = ET.SubElement(root, "ProfileAction", buildConfiguration="Release")
    for element in (launch, profile):
        reference(ET.SubElement(element, "BuildableProductRunnable", runnableDebuggingMode="0"))
    ET.SubElement(root, "AnalyzeAction", buildConfiguration="Debug")
    ET.SubElement(root, "ArchiveAction", buildConfiguration="Release", revealArchiveInOrganizer="YES")
    folder = path / "xcshareddata" / "xcschemes"
    folder.mkdir(parents=True)
    ET.indent(root)
    ET.ElementTree(root).write(folder / (name + ".xcscheme"), encoding="utf-8", xml_declaration=True)


def write_project(root: Path, c):
    name = c["project_name"]
    path = root / (name + ".xcodeproj")
    p = Project()
    project = p.add("PBXProject")
    settings = dict(SDKROOT="iphoneos", IPHONEOS_DEPLOYMENT_TARGET=c["minimum_ios"],
                    CLANG_ENABLE_MODULES="YES", CLANG_ENABLE_OBJC_ARC="YES", SWIFT_VERSION="5.0",
                    CODE_SIGN_STYLE="Automatic", PRODUCT_NAME="$(TARGET_NAME)",
                    TARGETED_DEVICE_FAMILY="1" if c["devices"] == "iphone" else "1,2")
    main = dict(PRODUCT_BUNDLE_IDENTIFIER=c["bundle_id"], INFOPLIST_FILE="Sources/Resources/Info.plist",
                MARKETING_VERSION="1.0", CURRENT_PROJECT_VERSION="1",
                LD_RUNPATH_SEARCH_PATHS=["$(inherited)", "@executable_path/Frameworks"],
                HEADER_SEARCH_PATHS=["$(inherited)", "$(SRCROOT)/Sources/**"])
    source, app = p.target(root / "Sources", name, main, [])
    proxy = p.add("PBXContainerItemProxy", containerPortal=project, proxyType=1,
                  remoteGlobalIDString=app, remoteInfo=name)
    dependency = p.add("PBXTargetDependency", target=app, targetProxy=proxy)
    test, tests = p.target(root / "StarterUITests", "StarterUITests",
                           dict(PRODUCT_BUNDLE_IDENTIFIER=c["bundle_id"] + ".uitests",
                                GENERATE_INFOPLIST_FILE="YES", TEST_TARGET_NAME=name), [dependency])
    group = p.add("PBXGroup", children=[source, test, p.products], sourceTree="<group>")
    p.objects[project].update(attributes={"TargetAttributes": {tests: {"TestTargetID": app}}},
                              buildConfigurationList=p.configurations(settings, project=True),
                              compatibilityVersion="Xcode 14.0", developmentRegion=c["languages"][0],
                              knownRegions=c["languages"] + ["Base"], mainGroup=group,
                              productRefGroup=p.products, projectDirPath="", projectRoot="", targets=p.targets)
    doc = dict(archiveVersion=1, classes={}, objectVersion=56, objects=p.objects, rootObject=project)
    path.mkdir()
    (path / "project.pbxproj").write_text("// !$*UTF8*$!\n" + encode(doc) + "\n", encoding="utf-8")
    scheme(path, name, app, tests)
