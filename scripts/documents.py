"""Select draft sections from verified starter behavior and supplied facts only."""
from pathlib import Path
import re
from html import escape

BASE = Path(__file__).resolve().parents[1] / "assets" / "documents"


def plain_text(value):
    # Keep embedded links, images and HTML out of user-supplied Markdown fields.
    value = escape(value, quote=False)
    return "".join("\\" + ch if ch in "\\\x60*_[]|~#" else ch for ch in value)


def write_documents(root, c):
    if not c["documents"]:
        return
    code = c["document_language"]
    zh = code == "zh-Hans"
    entry = c["content"].get(code, c["content"][c["languages"][0]])
    libraries = [name for key, name in (("keyboard", "IQKeyboardManagerSwift"), ("alamofire", "Alamofire")) if c[key]]
    values = dict(name=entry["name"], summary=entry["about"],
                  operator=c.get("operator", "【待确认运营主体】" if zh else "[Confirm operator]"),
                  contact=c.get("contact", "【待补充联系方式】" if zh else "[Add contact]"),
                  data=c.get("data_notes", "【待核对新增功能的数据流】" if zh else "[Review added features and data flows]"),
                  terms=c.get("terms_notes", "【待核对服务范围、账号和付费规则】" if zh else "[Confirm service, accounts and billing]"),
                  sdk=", ".join(libraries) or ("未选用可选库" if zh else "No optional libraries selected"),
                  local=("用户手动选择的外观偏好保存在本机，改选跟随系统可恢复默认外观。" if zh else
                         "The app stores your appearance preference locally. Select System to restore the default.")
                        if c["appearance"] == "selectable" else
                        ("当前配置不提供应用内外观偏好设置。" if zh else "This configuration has no in-app appearance selector."))
    folder = root / "Docs"
    folder.mkdir()
    for item in c["documents"]:
        text = (BASE / code / (item + ".md")).read_text(encoding="utf-8")
        name = "PrivacyPolicy.md" if item == "privacy" else "TermsOfUse.md"
        (folder / name).write_text(re.sub(r"@@([a-z]+)@@", lambda m: plain_text(values[m[1]]), text), encoding="utf-8")
