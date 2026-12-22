#!/usr/bin/env python3
"""Offline generator checks. Run the generated iPhone UI tests separately."""
import copy
import itertools
import json
from pathlib import Path
import plistlib
import tempfile
import unittest
from xml.etree import ElementTree as ET

from config import load, validate
from generate import generate

EXAMPLE = Path(__file__).resolve().parents[1] / "references" / "example.json"


class StarterTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.c = load(EXAMPLE)

    def test_matrix(self):
        options = [(False, False, False)] + [(True, k, a) for k, a in itertools.product((False, True), repeat=2)]
        stacks = ("swiftui", "swift-uikit", "objc")
        modes = ("system", "light", "dark", "selectable")
        for index, (stack, prefs, mode) in enumerate(itertools.product(stacks, options, modes)):
            with self.subTest(stack=stack, pods=prefs, appearance=mode):
                pods, keyboard, alamofire = prefs
                c = dict(self.c, stack=stack, appearance=mode, pods=pods, keyboard=keyboard, alamofire=alamofire)
                output = generate(validate(c), self.root / ("project " + str(index)))
                sources = output / "Sources"
                proj = output / (c["project_name"] + ".xcodeproj")
                scheme = ET.parse(next(proj.rglob("*.xcscheme")))
                pbx = (proj / "project.pbxproj").read_text(encoding="utf-8")
                for reference in scheme.findall(".//BuildableReference"):
                    self.assertIn(reference.attrib["BlueprintIdentifier"], pbx)
                self.assertEqual(bool(list(sources.rglob("*.m"))), stack == "objc")
                self.assertEqual(bool(list(sources.rglob("*.swift"))), stack != "objc" or keyboard or alamofire)
                self.assertEqual((output / "Podfile").exists(), pods)
                if stack == "objc" and not (keyboard or alamofire):
                    self.assertFalse(list(output.rglob("*.swift")))
                info = plistlib.loads((sources / "Resources/Info.plist").read_bytes())
                self.assertEqual("UIApplicationSceneManifest" in info, stack != "swiftui")
                for lang in c["languages"]:
                    self.assertTrue((sources / "Resources" / (lang + ".lproj") / "InfoPlist.strings").is_file())
                manifest = plistlib.loads((sources / "Resources/PrivacyInfo.xcprivacy").read_bytes())
                self.assertFalse(manifest["NSPrivacyTracking"])
                self.assertEqual((sources / "ThirdParty/KeyboardSetup.swift").is_file(), keyboard)
                for path in sources.rglob("*"):
                    if not path.is_file() or path.suffix not in (".swift", ".m", ".h"):
                        continue
                    code = path.read_text(encoding="utf-8")
                    self.assertIn(path.name, pbx)
                    self.assertNotIn("@@", code)
                    if path.name == "HTTPClient.swift":
                        self.assertEqual("import Alamofire" in code, alamofire)
                self.assertEqual(len(list((output / "Docs").glob("*.md"))), 2)

    def test_reject_invalid_or_overwrite(self):
        for delta in (dict(project_name="../Other"), dict(stack="web"), dict(bundle_id="foo.*"),
                      dict(keyboard=True), dict(alamofire=True), dict(pods="false"), dict(languages=["../en"]),
                      dict(icons=["leaf", 'bad")']), dict(documents=["unknown"]), dict(unknown=1),
                      dict(content=None), dict(minimum_ios="15.0")):
            with self.subTest(delta=delta), self.assertRaises(ValueError):
                validate(dict(self.c, **delta))
        sentinel = self.root / "original"
        sentinel.write_bytes(b"unchanged")
        with self.assertRaises(ValueError):
            generate(self.c, self.root)
        self.assertEqual(sentinel.read_bytes(), b"unchanged")
        alias = self.root / "orphan"
        alias.symlink_to(self.root / "missing")
        with self.assertRaises(ValueError):
            generate(self.c, alias)
        self.assertTrue(alias.is_symlink())
        duplicate = self.root / "duplicate.json"
        duplicate.write_text('{"name":"A","name":"B"}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            load(duplicate)

    def test_localization_and_drafts(self):
        c = copy.deepcopy(self.c)
        c["content"]["en"]["tabs"][0]["items"].pop()
        with self.assertRaises(ValueError):
            validate(c)
        c["languages"] = ["fr"]
        fr = c["content"]["en"]
        c["content"] = {"fr": fr}
        with self.assertRaises(ValueError):
            validate(c)
        fr["labels"] = dict(settings="Réglages", appearance="Apparence", system="Système",
                            light="Clair", dark="Sombre", about="À propos", cancel="Annuler")
        fr["tabs"][0]["items"][0][1] = 'Un "exemple" à 100%.\nDeuxième ligne.'
        for i, docs in enumerate(([], ["privacy"], ["terms"])):
            c.update(documents=docs, document_language="en", operator="A & B ![x](https://example.org/x) <img>", contact="help@example.org")
            folder = generate(validate(c), self.root / str(i))
            emitted = list((folder / "Docs").glob("*.md"))
            self.assertEqual(len(emitted), len(docs))
            for file in emitted:
                text = file.read_text(encoding="utf-8")
                self.assertIn("help@example.org", text)
                self.assertNotIn("![x](", text)
                self.assertNotIn("<img>", text)
                self.assertNotIn("@@", text)
            table = folder / "Sources/Resources/fr.lproj/Localizable.strings"
            for line in table.read_text(encoding="utf-8").splitlines():
                json.loads(line.split(" = ", 1)[1][:-1])
            self.assertFalse((folder / "Sources/Resources/en.lproj").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
