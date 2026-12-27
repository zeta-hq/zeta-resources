"""Build and validate the only two files allowed on the public ZETA origin."""
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

FILES = {"styles/tokens.css": "text/css", "brand/brand-icon.svg": "image/svg+xml"}


def validate(bundle):
    rev, files = bundle["version"], bundle["files"]
    if not re.fullmatch("[0-9a-f]{40}", rev) or files.keys() != FILES.keys():
        raise ValueError("unexpected revision or file set")
    for path, content in files.items():
        data = content.encode()
        if not 0 < len(data) <= 256 * 1024 or hashlib.sha256(data).hexdigest() != bundle["sha256"][path]:
            raise ValueError(path)
    css = files["styles/tokens.css"]
    if re.search(r"@import|url\s*\(|</|\\", css, re.I) or css.count("{") != css.count("}"):
        raise ValueError("tokens must be self-contained")
    for key in ("--zeta-color-action-primary", "--zeta-color-surface-canvas", "--zeta-font-family-display"):
        if key + ":" not in css:
            raise ValueError(key)
    svg = files["brand/brand-icon.svg"]
    if "<!" in svg or "<?" in svg:
        raise ValueError("SVG directives")
    root = ET.fromstring(svg)
    if root.tag != "{http://www.w3.org/2000/svg}svg":
        raise ValueError("SVG root")
    for el in root.iter():
        if el.tag not in {"{http://www.w3.org/2000/svg}"+k for k in ("svg","title","desc","g","path","rect","circle","polygon")}:
            raise ValueError(el.tag)
        for key, value in el.attrib.items():
            if key not in {"viewBox","role","aria-labelledby","id","d","fill","stroke","stroke-width","width","height","x","y","r","cx","cy","points","transform","opacity"} or "url" in value.lower() or "\\" in value:
                raise ValueError(key)
    return rev


def build(rev):
    spec = json.loads(Path("resources.json").read_text())["assets"]
    if not all(any(a["path"] == p and a["contentType"] == t for a in spec.values()) for p,t in FILES.items()):
        raise ValueError("resources.json mismatch")
    files = {path: Path(path).read_text(encoding="utf-8") for path in FILES}
    hashes = {p: hashlib.sha256(v.encode()).hexdigest() for p,v in files.items()}
    bundle = dict(version=rev, files=files, sha256=hashes)
    validate(bundle)
    return bundle


if __name__ == "__main__":
    print(json.dumps(build(sys.argv[1]), ensure_ascii=False))
