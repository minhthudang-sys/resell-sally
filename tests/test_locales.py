"""Tests for translating listing.json values into the language the Vinted site shows."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import locales as L  # noqa: E402

EXAMPLE = json.loads((ROOT / "examples/example-item/listing.json").read_text(encoding="utf-8"))
GERMAN = dict(
    EXAMPLE,
    category={"search": "pullover mit v-ausschnitt", "name": "Pullover mit V-Ausschnitt",
              "path": "Damen > Kleidung > Pullover & Strickpullover > Pullover"},
    brand="Keine Marke",
    condition="Gut",
    colours=["Blau"],
    materials=["Baumwolle", "Nylon"],
    parcel="Mittel",
)


class TranslateTest(unittest.TestCase):
    def test_every_language_file_loads(self):
        for lang in L.LANGUAGES:
            data = L.load_locale(lang)
            self.assertEqual(data["language"], lang)
            self.assertEqual(set(data["labels"]), {"brand", "size", "condition", "colours", "material"})

    def test_german_tables_use_english_keys(self):
        de = L.load_locale("de")
        self.assertEqual(set(de["conditions"]),
                         {"New with tags", "New without tags", "Very good", "Good", "Satisfactory"})
        self.assertEqual(set(de["parcels"]), {"Small", "Medium", "Large"})

    def test_values(self):
        self.assertEqual(L.translate("conditions", "Very good", "de"), "Sehr gut")
        self.assertEqual(L.translate("conditions", "Sehr gut", "en"), "Very good")
        self.assertEqual(L.translate("conditions", "Sehr gut", "de"), "Sehr gut")
        self.assertEqual(L.translate("colours", "Black", "en"), "Black")
        self.assertEqual(L.translate("parcels", "Large", "de"), "Groß")
        with self.assertRaises(L.MissingTranslation):
            L.translate("colours", "Ultraviolet", "de")

    def test_sizes(self):
        self.assertEqual(L.translate_size("13 years / 158 cm", "de"), "13 Jahre / 158 cm")
        self.assertEqual(L.translate_size("13 Jahre / 158 cm", "en"), "13 years / 158 cm")
        self.assertEqual(L.translate_size("One size", "de"), "Einheitsgröße")
        self.assertEqual(L.translate_size("Einheitsgröße", "en"), "One size")
        self.assertEqual(L.translate_size("XS", "de"), "XS")

    def test_english_category_is_kept_as_written_on_an_english_site(self):
        cat = {"search": "shorts", "name": "High-waisted shorts", "path": "Women > Clothing"}
        self.assertEqual(L.translate_category(cat, "en"), cat)

    def test_category_to_german(self):
        cat = {"search": "crop top", "name": "Crop tops", "path": "Women > Clothing > Tops & t-shirts"}
        self.assertEqual(L.translate_category(cat, "de"),
                         {"search": "bauchfreie tops", "name": "Bauchfreie Tops",
                          "path": "Damen > Kleidung > Tops & T-Shirts"})

    def test_shortened_path_still_finds_the_category(self):
        cat = {"search": "beanies", "name": "Beanies", "path": "Women > Hats & caps"}
        self.assertEqual(L.translate_category(cat, "de")["path"], "Damen > Accessoires > Hüte & Mützen")

    def test_german_category_to_english(self):
        self.assertEqual(L.translate_category(GERMAN["category"], "en")["name"], "V-neck jumpers")

    def test_category_block_for_the_language_wins(self):
        own = {"search": "x", "name": "X", "path": "Y"}
        cat = {"search": "a", "name": "Nope", "path": "", "de": own}
        self.assertEqual(L.translate_category(cat, "de"), own)

    def test_unknown_category(self):
        cat = {"search": "a", "name": "Nope", "path": "Women"}
        self.assertEqual(L.translate_category(cat, "en"), cat)
        with self.assertRaises(L.MissingTranslation):
            L.translate_category(cat, "de")

    def test_english_and_german_listings_give_the_same_form(self):
        for lang in L.LANGUAGES:
            self.assertEqual(L.localize(EXAMPLE, lang), L.localize(GERMAN, lang), lang)
        self.assertEqual(L.localize(EXAMPLE, "de")["materials"], ["Baumwolle", "Nylon"])
        self.assertEqual(L.localize(GERMAN, "en")["brand"], "No brand")

    def test_unsupported_language(self):
        with self.assertRaises(ValueError):
            L.load_locale("xx")


class CheckCommandTest(unittest.TestCase):
    """`fill_listing.py --check` on the example item and on a German copy of it, with placeholder photos."""

    def run_check(self, listing, *extra):
        from PIL import Image

        with tempfile.TemporaryDirectory() as tmp:
            item = Path(tmp) / "item"
            (item / "photos").mkdir(parents=True)
            for name in listing["photos"]:
                Image.new("RGB", (8, 8)).save(item / name)
            (item / "listing.json").write_text(json.dumps(listing, ensure_ascii=False), encoding="utf-8")
            return subprocess.run([sys.executable, str(ROOT / "tools/fill_listing.py"), str(item), "--check", *extra],
                                  capture_output=True, text=True, encoding="utf-8")

    def test_example(self):
        result = self.run_check(EXAMPLE)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("en: ok", result.stdout)
        self.assertIn("de: ok", result.stdout)

    def test_german_values(self):
        for lang in ("auto", "en", "de"):
            result = self.run_check(GERMAN, "--ui-language", lang)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_missing_translation_fails_for_a_fixed_language(self):
        result = self.run_check(dict(EXAMPLE, colours=["Ultraviolet"]), "--ui-language", "de")
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
