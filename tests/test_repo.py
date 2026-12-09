"""Checks that keep the docs, the assistant instructions and the photo tool honest."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def hard_rules(path):
    text = (ROOT / path).read_text(encoding="utf-8")
    return text.split("## Hard rules", 1)[1].split("\n## ", 1)[0].strip()


class InstructionsTest(unittest.TestCase):
    def test_agents_md_has_the_same_hard_rules_as_claude_md(self):
        self.assertEqual(hard_rules("AGENTS.md"), hard_rules("CLAUDE.md"))

    def test_categories_in_the_tips_exist(self):
        known = {en for en, _ in json.loads((ROOT / "locales/categories.json").read_text(encoding="utf-8")).values()}
        tips = (ROOT / "docs/vinted-tips.md").read_text(encoding="utf-8")
        paths = re.findall(r"^\| [^|]+ \| ([^|]+ > [^|]+) \|$", tips, flags=re.M)
        self.assertTrue(paths)
        for path in paths:
            if path.strip() != "Category (path > name)":
                self.assertIn(path.strip(), known)


class PreparePhotosTest(unittest.TestCase):
    def test_converts_rotates_and_strips_metadata(self):
        from PIL import Image

        with tempfile.TemporaryDirectory() as tmp:
            src, item = Path(tmp) / "inbox", Path(tmp) / "item"
            src.mkdir()
            exif = Image.Exif()
            exif[0x0112] = 6  # rotated 90 degrees
            exif[0x8825] = {1: "N", 2: (52.0, 31.0, 0.0)}  # GPS
            Image.new("RGB", (40, 30)).save(src / "b.jpg", exif=exif.tobytes())
            Image.new("RGB", (20, 20)).save(src / "a.png")
            subprocess.run([sys.executable, str(ROOT / "tools/prepare_photos.py"), str(src), str(item)],
                           check=True, capture_output=True)
            with Image.open(item / "photos/1.jpg") as first, Image.open(item / "photos/2.jpg") as second:
                self.assertEqual(first.size, (20, 20))
                self.assertEqual(second.size, (30, 40))
                self.assertEqual(dict(second.getexif()), {})

    def test_reads_heic(self):
        from PIL import Image
        from pillow_heif import register_heif_opener

        register_heif_opener()
        with tempfile.TemporaryDirectory() as tmp:
            src, item = Path(tmp) / "inbox", Path(tmp) / "item"
            src.mkdir()
            Image.new("RGB", (16, 16), "blue").save(src / "photo.heic")
            subprocess.run([sys.executable, str(ROOT / "tools/prepare_photos.py"), str(src), str(item)],
                           check=True, capture_output=True)
            with Image.open(item / "photos/1.jpg") as out:
                self.assertEqual(out.format, "JPEG")


if __name__ == "__main__":
    unittest.main()
