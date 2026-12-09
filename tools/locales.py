"""Translate listing.json values into the text a Vinted site in a given language shows.

listing.json uses the English names. Each language's file in locales/ maps them to that language.
German values in listing.json work too: they are mapped back to English first.
"""
import json
import re
from functools import lru_cache
from pathlib import Path

LOCALES_DIR = Path(__file__).resolve().parent.parent / "locales"
LANGUAGES = ["en", "de"]
TABLES = ["conditions", "parcels", "colours", "materials"]


class MissingTranslation(Exception):
    pass


@lru_cache(maxsize=None)
def load_locale(lang):
    import yaml

    if lang not in LANGUAGES:
        raise ValueError(f'Site language "{lang}" is not supported. Supported: {", ".join(LANGUAGES)}')
    data = yaml.safe_load((LOCALES_DIR / f"{lang}.yaml").read_text(encoding="utf-8"))
    for table in TABLES + ["sizes"]:
        data.setdefault(table, {})
    return data


@lru_cache(maxsize=None)
def _categories():
    """[{lang: full path}] for every category in locales/categories.json."""
    raw = json.loads((LOCALES_DIR / "categories.json").read_text(encoding="utf-8"))
    return [{"en": en, "de": de} for en, de in raw.values()]


def to_english(table, value):
    """English name for a value given in English or in any supported language."""
    for lang in LANGUAGES:
        for en, local in load_locale(lang)[table].items():
            if value == local:
                return en
    return value


def translate(table, value, lang):
    """Text the site in `lang` shows for `value` (a condition, parcel size, colour or material)."""
    en = to_english(table, value)
    if lang == "en":
        return en
    mapping = load_locale(lang)[table]
    if en not in mapping:
        raise MissingTranslation(f'No {lang} name for {table[:-1]} "{value}". Add it to locales/{lang}.yaml.')
    return mapping[en]


def translate_size(value, lang):
    """Size as the site shows it: letters and numbers stay, words like "One size" or "years" are translated."""
    en = value
    for other in LANGUAGES:
        words = load_locale(other)["sizes"]
        for en_word, local in words.items():
            if en_word == "years":
                en = re.sub(rf"\b{re.escape(local)}\b", "years", en)
            elif en == local:
                en = en_word
    if lang == "en":
        return en
    words = load_locale(lang)["sizes"]
    if en in words:
        return words[en]
    if "years" in words:
        return re.sub(r"\byears\b", words["years"], en)
    return en


def translate_category(category, lang):
    """{"search", "name", "path"} for the site in `lang`.

    `category` is listing.json's category in English or German. A block for the language itself,
    e.g. "de": {"search": ..., "name": ..., "path": ...}, is used as it is.
    """
    if lang in category:
        return category[lang]
    found = _find_category(category["name"], category.get("path", ""))
    if found is None:
        if lang == "en":
            return category
        full = " > ".join(p for p in (category.get("path"), category["name"]) if p)
        raise MissingTranslation(
            f'No {lang} name for category "{full}". Check it, or add a "{lang}" block to it in listing.json.'
        )
    paths, written_in = found
    if written_in == lang:
        return category
    parts = paths[lang].split(" > ")
    return {"search": parts[-1].lower(), "name": parts[-1], "path": " > ".join(parts[:-1])}


def _find_category(name, path):
    """(paths by language, language the category was written in), or None.

    `path` may be shortened, e.g. "Women > Clothing" or "Women > Hats & caps": its parts only have to
    appear in order in the full path.
    """
    wanted = [p for p in path.split(" > ") if p]
    for paths in _categories():
        for lang, local in paths.items():
            parts = local.split(" > ")
            if parts[-1] == name and _in_order(wanted, parts[:-1]):
                return paths, lang
    return None


def _in_order(wanted, parts):
    it = iter(parts)
    return all(any(w == p for p in it) for w in wanted)


def localize(listing, lang):
    """The listing's form values in `lang`. Raises MissingTranslation for anything it can't translate."""
    out = {
        "brand": listing["brand"],
        "category": translate_category(listing["category"], lang),
        "size": translate_size(listing["size"], lang),
        "condition": translate("conditions", listing["condition"], lang),
        "colours": [translate("colours", c, lang) for c in listing.get("colours", [])],
        "materials": [translate("materials", m, lang) for m in listing.get("materials", [])],
    }
    if listing.get("parcel"):
        out["parcel"] = translate("parcels", listing["parcel"], lang)
    if listing["brand"] in ("No brand", "Keine Marke"):
        out["brand"] = "No brand"
    return out
