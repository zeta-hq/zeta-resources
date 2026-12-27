import re
import unittest
from pathlib import Path


STYLES = Path(__file__).resolve().parents[1] / "styles"
CSS = (STYLES / "tokens.css").read_text(encoding="utf-8")


def colors_for(theme):
    colors = {}
    for selector, body in re.findall(r"([^{}]+)\{([^{}]+)\}", CSS):
        target = re.search(r"""data-theme=['"](\w+)['"]""", selector)
        if not target or target[1] == theme:
            colors.update(re.findall(r"--zeta-color-([\w-]+):\s*([^;]+);", body))
    return colors


def luminance(colors, name):
    value = colors[name]
    alias = re.fullmatch(r"var\(--zeta-color-([\w-]+)\)", value)
    if alias:
        return luminance(colors, alias[1])

    def linear(channel):
        c = channel / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = map(linear, bytes.fromhex(value[1:]))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


class TokenTests(unittest.TestCase):
    def test_scss_maps_each_css_token_once(self):
        names = set(re.findall(r"--(zeta-[\w-]+):", CSS))
        scss = (STYLES / "tokens.scss").read_text(encoding="utf-8")
        aliases = re.findall(r"\$(zeta-[\w-]+):\s*([^;]+);", scss)
        self.assertCountEqual(aliases, [(name, f"var(--{name})") for name in names])

    def test_contrast(self):
        for theme in ("dark", "light"):
            colors = colors_for(theme)

            def check(fg, bg, minimum=4.5):
                with self.subTest(theme=theme, foreground=fg, background=bg):
                    low, high = sorted((luminance(colors, fg), luminance(colors, bg)))
                    self.assertGreaterEqual((high + 0.05) / (low + 0.05), minimum)

            labels = ("text-primary", "text-secondary", "text-muted", "status-danger",
                      "status-success", "status-info", "status-warning", "status-accent")
            for surface in ("surface-canvas", "surface-base", "surface-raised", "surface-overlay"):
                for text in labels:
                    check(text, surface)
                check("focus-ring", surface, 3)
                check("border-strong", surface, 3)
            for primary in ("action-primary", "action-primary-hover", "action-primary-active"):
                for label in ("text-inverse", "surface-canvas", "surface-base"):
                    check(label, primary)
            check("text-primary", "action-secondary")
            check("text-primary", "action-secondary-hover")


if __name__ == "__main__":
    unittest.main()
