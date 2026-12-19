import pathlib
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dark  # noqa: E402


class DarkTest(unittest.TestCase):
    def test_swaps_the_neutrals_once(self):
        svg = '<path stroke="#3d4a57" fill="#F6F5F0"/><path fill="#d9d6cb" stroke="#e0782f"/>'
        self.assertEqual(
            dark.darken(svg),
            '<path stroke="#e8e6e0" fill="#3d4a57"/><path fill="#5e6b78" stroke="#e0782f"/>')

    def test_builds_a_theme_that_inherits_the_light_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / "Manzolo-Dark"
            subprocess.run([sys.executable, "-B", str(HERE / "dark.py"),
                            str(HERE.parent), str(out)], check=True)
            theme = (out / "index.theme").read_text()
            self.assertIn("Name=Manzolo-Dark\n", theme)
            self.assertIn("Inherits=Manzolo,Adwaita", theme)
            light = sorted(p.relative_to(HERE.parent) for p in HERE.parent.glob("scalable/*/*.svg"))
            darkened = sorted(p.relative_to(out) for p in out.glob("scalable/*/*.svg"))
            self.assertEqual(light, darkened)
            folder = (out / "scalable/places/folder.svg").read_text()
            self.assertNotIn('stroke="#3d4a57"', folder)
            self.assertIn('stroke="#e8e6e0"', folder)


if __name__ == "__main__":
    unittest.main()
