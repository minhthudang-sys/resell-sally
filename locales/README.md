# Site languages

`fill_listing.py` finds fields on Vinted's "Sell an item" form by their visible text, which depends on
the language of the Vinted site. Each file here holds that text for one language:

| File | Language |
| --- | --- |
| `en.yaml` | English (the names `listing.json` uses) |
| `de.yaml` | German |
| `categories.json` | Category paths in English and German, by Vinted category id |

`listing.json` keeps English names, so an item works with either site language. German names in
`listing.json` work too.

## Add a language

1. Copy `de.yaml` to `<code>.yaml` (e.g. `fr.yaml`), set `language:` and translate the values. Use the
   exact text your Vinted site shows.
2. Add `<code>` to `LANGUAGES` in `tools/locales.py`.
3. For categories, either add the language to `categories.json` or give the category in that language
   in `listing.json` (see `docs/upload-tool.md`).

`categories.json` was built on 2026-12-09 from the public category lists of vinted.co.uk (English) and
vinted.de (German). Vinted changes categories now and then; a category missing here can always be given
directly in `listing.json`.
