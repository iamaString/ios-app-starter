"""Validate the complete brief before creating or modifying any project files."""
import json
import re
import unicodedata


LABELS = {
    "en": dict(settings="Settings", appearance="Appearance", system="System", light="Light",
               dark="Dark", about="About", cancel="Cancel"),
    "zh-Hans": dict(settings="设置", appearance="外观", system="跟随系统", light="浅色",
                    dark="深色", about="关于", cancel="取消"),
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def check_text(value, field, limit=4000):
    require(isinstance(value, str) and value.strip() and len(value) <= limit
            and all(unicodedata.category(ch) not in ("Cc", "Cs") or ch == "\n" for ch in value),
            f"Expected nonempty plain text ({limit} characters max) for {field}")


def keys(value, required, optional=()):
    require(isinstance(value, dict), "Expected a JSON object")
    missing = set(required) - value.keys()
    unknown = value.keys() - set(required) - set(optional)
    require(not missing, f"Missing fields {sorted(missing)}")
    require(not unknown, f"Unexpected fields {sorted(unknown)}")


def string_list(items, field):
    require(isinstance(items, list) and all(isinstance(item, str) for item in items)
            and len(set(items)) == len(items), f"Expected distinct strings in {field}")


def validate(c):
    keys(c, ("project_name", "bundle_id", "stack", "pods", "keyboard", "alamofire",
             "documents", "languages", "appearance", "devices", "minimum_ios", "icons", "content"),
         ("document_language", "operator", "contact", "data_notes", "terms_notes"))
    name = c["project_name"]
    require(isinstance(name, str) and re.fullmatch("[A-Za-z][A-Za-z0-9]{0,47}", name)
            and name.lower() not in ("starteruitests", "swift", "swiftui", "foundation", "uikit",
                                     "alamofire", "iqkeyboardmanagerswift", "xctest", "pods"),
            "Choose a distinct ASCII project_name starting with a letter, up to 48 letters/digits")
    bundle = c["bundle_id"]
    require(isinstance(bundle, str) and len(bundle) <= 220
            and re.fullmatch(r"[a-zA-Z0-9]+(?:-[a-zA-Z0-9]+)*(?:\.[a-zA-Z0-9]+(?:-[a-zA-Z0-9]+)*)+", bundle),
            "Use a reverse-domain bundle_id with letters, digits, hyphens and dots")
    require(c["stack"] in ("swiftui", "swift-uikit", "objc"), "Invalid stack")
    for key in ("pods", "keyboard", "alamofire"):
        require(type(c[key]) is bool, f"{key} must be a JSON boolean")
    require(c["pods"] or not (c["keyboard"] or c["alamofire"]), "Optional SDKs require pods=true")
    require(c["appearance"] in ("selectable", "light", "dark", "system"), "Invalid appearance")
    require(c["devices"] in ("iphone", "universal"), "Invalid devices")
    require(isinstance(c["minimum_ios"], str) and re.fullmatch(r"(?:17|18|26|27)\.[0-9]", c["minimum_ios"]),
            "Use a supported iOS deployment version, e.g. 17.0 or 18.0")
    string_list(c["documents"], "documents")
    require(set(c["documents"]) <= {"privacy", "terms"}, "Invalid documents")
    if c["documents"]:
        require(c.get("document_language") in LABELS if isinstance(c.get("document_language"), str) else False,
                "Set document_language to zh-Hans or en")
    for field in ("operator", "contact", "data_notes", "terms_notes"):
        if field in c:
            check_text(c[field], field)
    langs = c["languages"]
    string_list(langs, "languages")
    require(langs and all(re.fullmatch(r"[a-z]{2,3}(?:-[A-Z][a-z]{3})?(?:-[A-Z]{2}|-\d{3})?", s)
                          for s in langs), "Expected language tags, e.g. zh-Hans, en, ja")
    keys(c["content"], langs)
    icons = c["icons"]
    require(isinstance(icons, list) and 1 <= len(icons) <= 4
            and all(isinstance(x, str) and re.fullmatch(r"[a-z0-9.]{1,80}", x) for x in icons),
            "Choose 1 to 4 SF Symbols. A Settings tab is added separately")
    shape = None
    for lang, entry in c["content"].items():
        keys(entry, ("name", "about", "tabs"), ("labels",))
        check_text(entry["name"], lang + ".name", 80)
        require(not any(ch in entry["name"] for ch in ("\n", "$(", "\x24{")), "Invalid display name")
        check_text(entry["about"], lang + ".about")
        labels = entry.get("labels", LABELS.get(lang))
        require(labels is not None, f"Supply translated labels for {lang}")
        keys(labels, LABELS["en"])
        for label in labels.values():
            check_text(label, lang + ".labels", 60)
        tabs = entry["tabs"]
        require(isinstance(tabs, list) and len(tabs) == len(icons), f"Tab/icon mismatch for {lang}")
        for tab in tabs:
            keys(tab, ("title", "items"))
            check_text(tab["title"], lang + ".tab.title", 60)
            require(isinstance(tab["items"], list) and tab["items"], "Every tab needs an item")
            for item in tab["items"]:
                require(isinstance(item, list) and len(item) == 2, "Each item is [title, detail]")
                check_text(item[0], "item.title", 160)
                check_text(item[1], "item.detail")
        counts = [len(t["items"]) for t in tabs]
        require(shape is None or counts == shape, "Match the number and order of entries across languages")
        shape = counts
    return c


def load(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, f"Duplicate JSON key {key}")
            result[key] = value
        return result
    return validate(json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique))
