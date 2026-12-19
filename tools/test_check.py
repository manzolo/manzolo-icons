#!/usr/bin/env python3
"""Exercise the checker's CLI with isolated, deliberately invalid themes."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
OPEN = ('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" '
        'viewBox="0 0 24 24" fill="none" stroke="#3d4a57" stroke-width="1.75" '
        'stroke-linecap="round" stroke-linejoin="round">')
GOOD = OPEN + '<path d="M4 4h16v16H4Z" fill="#f6f5f0"/></svg>'
THEME = '''[Icon Theme]
Name=Manzolo
Comment=Checker test fixture
Inherits=Adwaita,hicolor
Directories=scalable/mimetypes

[scalable/mimetypes]
Size=24
MinSize=8
MaxSize=512
Type=Scalable
Context=MimeTypes
'''
BADGE = ('<rect x="5" y="14" width="14" height="7" rx="1" fill="#3584e4"/>'
         '<text x="12" y="19" text-anchor="middle" font-family="sans-serif" '
         'font-weight="bold" font-size="6" fill="white" stroke="none">C</text>')


class CheckerTests(unittest.TestCase):
    def setUp(self):
        # All scratch data stays inside the repository, even when TMPDIR differs.
        self.temporary = tempfile.TemporaryDirectory(prefix=".check-test-", dir=ROOT)
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.icons = self.root / "scalable" / "mimetypes"
        self.icons.mkdir(parents=True)
        (self.icons / "good.svg").write_text(GOOD, encoding="utf-8")
        self.index = self.root / "index.theme"
        self.index.write_text(THEME, encoding="utf-8")

    def run_checker(self):
        return subprocess.run([sys.executable, "-B", str(ROOT / "tools" / "check.py"), str(self.root)],
                              capture_output=True, text=True, check=False)

    def refused(self, svg, reason):
        (self.icons / "bad.svg").write_text(svg, encoding="utf-8")
        result = self.run_checker()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("scalable/mimetypes/bad.svg:", result.stderr)
        self.assertIn(reason, result.stderr)

    def bad_index(self, content, reason):
        self.index.write_text(content, encoding="utf-8")
        result = self.run_checker()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("index.theme:", result.stderr)
        self.assertIn(reason, result.stderr)

    def test_good_icon(self):
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("scalable/mimetypes: 1 icons", result.stdout)
        self.assertIn("OK: 1 SVG icons and index.theme", result.stdout)

    def test_good_badge(self):
        (self.icons / "badge.svg").write_text(OPEN + BADGE + "</svg>", encoding="utf-8")
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_malformed_xml(self):
        self.refused(OPEN + "<path></svg>", "cannot parse SVG")

    def test_wrong_namespace(self):
        self.refused(GOOD.replace("http://www.w3.org/2000/svg", "urn:not-svg"), "SVG namespace")

    def test_wrong_root(self):
        self.refused(GOOD.replace("<svg ", "<g ").replace("</svg>", "</g>"), "root must be an SVG")

    def test_viewbox(self):
        for value in ('viewBox="0 0 16 16"', ''):
            with self.subTest(value=value):
                self.refused(GOOD.replace('viewBox="0 0 24 24"', value), "viewBox must be exactly")

    def test_dimensions(self):
        for attribute in ("width", "height"):
            for value in ('16', '24px', ''):
                with self.subTest(attribute=attribute, value=value):
                    replacement = f'{attribute}="{value}"' if value else ''
                    self.refused(GOOD.replace(f'{attribute}="24"', replacement), f'{attribute} must be')

    def test_root_transform(self):
        self.refused(GOOD.replace('<svg ', '<svg transform="scale(1)" '), "root transforms")

    def test_palette(self):
        for attribute in ("fill", "stroke", "color", "stop-color", "flood-color", "lighting-color"):
            with self.subTest(attribute=attribute):
                self.refused(OPEN + f'<path d="M3 3h8" {attribute}="#123456"/></svg>', "color outside palette")

    def test_one_accent_only(self):
        self.refused(OPEN + '<circle cx="7" cy="7" r="3" fill="#3584e4"/>'
                     '<circle cx="17" cy="17" r="3" fill="#e0782f"/></svg>', "more than one accent")

    def test_root_outline_defaults(self):
        for attribute, value in (("fill", "none"), ("stroke", "#3d4a57"), ("stroke-width", "1.75"),
                                 ("stroke-linecap", "round"), ("stroke-linejoin", "round")):
            with self.subTest(attribute=attribute):
                self.refused(GOOD.replace(f' {attribute}="{value}"', '', 1), f"root {attribute} must be")

    def test_outline_overrides(self):
        for attribute, value, reason in (("stroke", "#3584e4", "outlines must use dark slate"),
                                         ("stroke-width", "2", "stroke-width must be 1.75"),
                                         ("stroke-linecap", "butt", "stroke-linecap must be round"),
                                         ("stroke-linejoin", "miter", "stroke-linejoin must be round")):
            with self.subTest(attribute=attribute):
                self.refused(OPEN + f'<path d="M3 3h8" {attribute}="{value}"/></svg>', reason)

    def test_forbidden_elements(self):
        for tag in ("image", "script", "style", "filter", "linearGradient", "radialGradient",
                    "meshgradient", "foreignObject", "animate", "set"):
            with self.subTest(tag=tag):
                self.refused(OPEN + f'<{tag}/></svg>', f"forbidden element <{tag}>")

    def test_external_references(self):
        for href in ("https://example.invalid/icon.svg", "//example.invalid/icon.svg", "file:///icon.svg",
                     "../other.svg#shape", "other.svg", "data:image/svg+xml;base64,PHN2Zy8+"):
            for attribute in ("href", "xlink:href"):
                with self.subTest(href=href, attribute=attribute):
                    self.refused(OPEN + f'<path xmlns:xlink="http://www.w3.org/1999/xlink" '
                                 f'd="M3 3h8" {attribute}="{href}"/></svg>', "external or embedded reference")

    def test_resource_urls(self):
        self.refused(OPEN + '<path d="M3 3h8" clip-path="url(https://example.invalid/a.svg#x)"/></svg>', "URL paint/resource references")

    def test_base_uri(self):
        self.refused(GOOD.replace('<svg ', '<svg xml:base="https://example.invalid/" '), "base URI overrides")

    def test_inline_style(self):
        self.refused(OPEN + '<path d="M3 3h8" style="fill:#123456"/></svg>', "style attributes are forbidden")

    def test_event_handler(self):
        self.refused(GOOD.replace('<svg ', '<svg onload="alert(1)" '), "event handler onload")

    def test_entities(self):
        self.refused('<!DOCTYPE svg [<!ENTITY test "test">]>' + GOOD, "DOCTYPE and entity declarations")

    def test_opacity(self):
        for attribute in ("opacity", "fill-opacity", "stroke-opacity"):
            with self.subTest(attribute=attribute):
                self.refused(OPEN + f'<path d="M3 3h8" {attribute}="0.5"/></svg>', "translucent colors")

    def test_badge_style(self):
        for before, after, reason in (
            ('font-family="sans-serif"', 'font-family="serif"', 'font-family'),
            ('font-weight="bold"', 'font-weight="normal"', 'font-weight'),
            ('stroke="none"', 'stroke="#3d4a57"', 'badge text stroke'),
            ('fill="white"', 'fill="#d9d6cb"', 'badge text must be white'),
            ('font-size="6"', 'font-size="4"', 'font-size'),
            ('font-size="6"', 'font-size="8"', 'font-size'),
            ('font-size="6"', 'font-size="nan"', 'font-size'),
            ('font-size="6"', '', 'font-size'),
            ('fill="#3584e4"', 'fill="#f6f5f0"', 'requires a colored rectangle'),
        ):
            with self.subTest(before=before, after=after):
                self.refused(OPEN + BADGE.replace(before, after) + '</svg>', reason)

    def test_badge_only_in_mimetypes(self):
        actions = self.root / "scalable" / "actions"
        actions.mkdir()
        (actions / "bad.svg").write_text(OPEN + BADGE + '</svg>', encoding="utf-8")
        result = self.run_checker()
        self.assertEqual(result.returncode, 1)
        self.assertIn("scalable/actions/bad.svg:", result.stderr)
        self.assertIn("reserved for MIME file-type badges", result.stderr)

    def test_unlisted_icon_directory(self):
        extra = self.root / "scalable" / "status"
        extra.mkdir()
        (extra / "good.svg").write_text(GOOD, encoding="utf-8")
        result = self.run_checker()
        self.assertEqual(result.returncode, 1)
        self.assertIn("index.theme: directory with icons is not listed: scalable/status", result.stderr)
        self.assertIn("scalable/status: 1 icons", result.stdout)

    def test_missing_index(self):
        self.index.unlink()
        result = self.run_checker()
        self.assertEqual(result.returncode, 1)
        self.assertIn("index.theme: cannot parse", result.stderr)

    def test_malformed_index(self):
        self.bad_index("not a section\n", "cannot parse index.theme")

    def test_missing_theme_section(self):
        self.bad_index(THEME.replace("[Icon Theme]", "[Wrong]"), "missing [Icon Theme]")

    def test_theme_metadata(self):
        for before, after, reason in (("Name=Manzolo", "Name=Wrong", "Name must be"),
                                      ("Inherits=Adwaita,hicolor", "Inherits=hicolor", "Inherits must be"),
                                      ("Comment=Checker test fixture", "Comment=", "missing Comment"),
                                      ("Directories=scalable/mimetypes", "Directories=", "Directories must list")):
            with self.subTest(before=before):
                self.bad_index(THEME.replace(before, after), reason)

    def test_directory_metadata(self):
        for key in ("Size", "MinSize", "MaxSize", "Type", "Context"):
            with self.subTest(key=key):
                lines = [line for line in THEME.splitlines() if not line.startswith(key + "=")]
                self.bad_index("\n".join(lines), f"] {key} must")

    def test_missing_directory_section(self):
        self.bad_index(THEME.split("[scalable/mimetypes]")[0], "missing [scalable/mimetypes]")

    def test_duplicate_directory(self):
        self.bad_index(THEME.replace("Directories=scalable/mimetypes", "Directories=scalable/mimetypes,scalable/mimetypes"), "Directories contains duplicates")

    def test_invalid_directory_paths(self):
        for directory in ("../outside", "/absolute", "scalable\\actions"):
            with self.subTest(directory=directory):
                self.bad_index(THEME.replace("Directories=scalable/mimetypes", f"Directories=scalable/mimetypes,{directory}"), "invalid directory path")

    def test_nonexistent_directory(self):
        self.bad_index(THEME.replace("Directories=scalable/mimetypes", "Directories=scalable/mimetypes,scalable/actions"), "listed directory does not exist")

    def test_empty_theme(self):
        (self.icons / "good.svg").unlink()
        result = self.run_checker()
        self.assertEqual(result.returncode, 1)
        self.assertIn("no SVG icons found", result.stderr)


if __name__ == "__main__":
    unittest.main()
