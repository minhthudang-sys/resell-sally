# Upload tool

Fills Vinted's "Sell an item" form for you, photos included, from an item's `listing.json`.
Playwright attaches to a Chrome window you're logged into, fills every field, takes a screenshot,
and stops. You review and click Upload. Filling never submits the form.

## One-time setup

```bash
./setup.sh                  # Windows: setup.bat. Creates .venv, installs the dependencies, creates config.local.yaml
./start-chrome.sh           # Windows: start-chrome.bat. Opens a separate Chrome window; log in to Vinted there once
```

Chrome needs its own profile folder (`chrome_profile_dir`) for remote control, so this window
is separate from your normal Chrome. Its Vinted login is remembered between runs.

## Per item

With the virtual environment active (`source .venv/bin/activate`, Windows: `.venv\Scripts\activate`):

```bash
./start-chrome.sh                                          # Windows: start-chrome.bat; if that window isn't open
python tools/prepare_photos.py inbox/<item> items/<item>   # HEIC -> JPG, GPS removed
python tools/fill_listing.py items/<item> --check          # validate listing.json + photos
python tools/fill_listing.py items/<item>                  # fill the form
python tools/fill_listing.py items/<item> --upload         # click Upload, only after the owner approved this item
```

`--site` and `--port` override `vinted_site` and `chrome_port` for one run.

## listing.json

Full sample: [`examples/example-item/listing.json`](../examples/example-item/listing.json).

| Field | Example | Notes |
| --- | --- | --- |
| title | "Mustermarke Strickpullover V-Ausschnitt blau M" | |
| description | "- ...\n- ..." | `\n` for new lines |
| category | {"search": "crop top", "name": "Crop tops", "path": "Women > Clothing > Tops & t-shirts"} | search text, exact result name, and the path shown under it |
| brand | "Zara" | exact name in Vinted's brand list, or "No brand" for Vinted's "List without brand" |
| size | "XS" | as shown in Vinted's size picker, e.g. "One size", "35", "13 years / 158 cm" |
| condition | "Very good" | New with tags, New without tags, Very good, Good, Satisfactory |
| colours | ["Black"] | optional, max 2 |
| materials | ["Polyester", "Viscose"] | optional, max 3 |
| price | 5 | number, in your site's currency |
| parcel | "Small" | optional: Small, Medium, Large |
| photos | ["photos/1.jpg", ...] | first one is the main photo, max 20 |

Write values with Vinted's English names, as in the table, or with the German ones (e.g. "Sehr gut",
"Bauchfreie Tops"). The tool translates them for the language your Vinted site shows, which it reads from
the page; set `vinted_ui_language: en` or `de` in your config, or `--ui-language`, to choose yourself.
`--check` tells you whether an item can be filled in on an English and a German site.

Category names come from `locales/categories.json`. If a category isn't found there, give it in the site's
language as an extra block:

```json
"category": {"search": "crop top", "name": "Crop tops", "path": "Women > Clothing > Tops & t-shirts",
             "de": {"search": "bauchfreie tops", "name": "Bauchfreie Tops", "path": "Damen > Kleidung > Tops & T-Shirts"}}
```

Some German names in `locales/de.yaml` (colours, materials) are still unverified and marked so. If a
field fails on the German site, check the text Vinted shows and fix it there.

## Vinted's own names

Use Vinted's wording, not the care label's:

- Polyamide is listed as "Nylon".
- Materials known to work: Acrylic, Alpaca, Cotton, Denim, Down, Elastane, Lace, Leather, Mohair, Nylon,
  Polyester, Satin, Velvet, Viscose, Wool.

Some category entries to copy:

| search | name | path |
| --- | --- | --- |
| crop top | Crop tops | Women > Clothing > Tops & t-shirts |
| tops | Other tops & t-shirts | Women > Clothing > Tops & t-shirts |
| shirts | Shirts | Women > Clothing > Tops & t-shirts |
| bodysuit | Bodysuits | Women > Clothing > Tops & t-shirts |
| v-neck jumpers | V-neck jumpers | Women > Clothing > Jumpers & sweaters > Jumpers |
| blazer | Blazers | Women > Clothing > Suits & blazers |
| overcoat | Overcoats & long coats | Women > Clothing > Outerwear > Coats |
| shacket | Shackets | Women > Clothing > Outerwear > Jackets |
| jeans | High waisted jeans | Women > Clothing > Jeans |
| trousers | Other trousers | Women > Clothing > Trousers & leggings |
| skirts | Knee-length skirts | Women > Clothing > Skirts |
| sports bras | Sports bras | Women > Clothing > Activewear |
| knee-high boots | Knee-high boots | Women > Shoes |
| scarves | Scarves & shawls | Women > Accessories |
| beanies | Beanies | Women > Hats & caps |
| plain t-shirts | Plain t-shirts | Men > Clothing |

## If a step fails

The script keeps going and lists the fields it couldn't fill at the end. Fill those by hand.
Vinted changes its site from time to time; if the same field fails every time, update
the selector in `tools/fill_listing.py`.
