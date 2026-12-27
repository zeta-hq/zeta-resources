import hashlib
import unittest
from bundle import build, validate


class BundleTest(unittest.TestCase):
    def test_hash_and_type(self):
        data = build("a"*40)
        data["files"]["styles/tokens.css"] += " "
        with self.assertRaises(ValueError):
            validate(data)

    def test_active_svg_is_not_a_brand_asset(self):
        data = build("b"*40)
        key = "brand/brand-icon.svg"
        svg = data["files"][key].replace("</svg>", "<script/></svg>")
        data["files"][key] = svg
        data["sha256"][key] = hashlib.sha256(svg.encode()).hexdigest()
        with self.assertRaises(ValueError):
            validate(data)
