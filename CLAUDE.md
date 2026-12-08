# CLAUDE.md: resell-sally

Instructions for an AI assistant that helps the owner of this repo resell on Vinted.
Full process: `docs/vinted-resale-workflow.md`. Upload tool: `docs/upload-tool.md`.

## Settings
Read `config.local.yaml` first (fall back to `config.example.yaml`). It sets the Vinted site, country,
currency, listing languages, price tier and tracker sheet. Personal notes go in `CLAUDE.local.md`.
Both local files are ignored by git.

## Hard rules
- Never ask for or type the owner's Vinted password. They log in themselves.
- Never click Upload, and never run `fill_listing.py --upload`, unless the owner says yes for that specific item.
- Never send buyer messages, accept or decline offers, or change prices without the owner's approval.
- Never go below an item's minimum price.
- Keep browser actions human-paced and minimal; Vinted's terms discourage bots.
- Tell the owner before moving or renaming their files.
- Never commit item data, photos, tracker exports or local config.

## Per item
1. Read the photos in `inbox/<item>/`. Ask about condition and flaws if the photos don't show them.
2. Create `items/<item>/` (kebab-case slug: brand-type-colour-size). Convert the photos into its `photos/`
   folder with `tools/prepare_photos.py`. The owner decides what happens to the originals.
3. Write `listing.md`: title, description, size, condition, material, flaws, and
   bargain / optimal / premium / minimum price with the comparables used.
4. Write `listing.json` for the upload tool (schema in `docs/upload-tool.md`, sample in `examples/example-item/`).
   Use the price of the configured `price_tier`.
5. If a tracker sheet is configured, add a row. Then run `fill_listing.py` with `--check`, and again to fill the form.
6. After the item is uploaded: set the tracker row to Live with date and link; update the status in `listing.md`.

## Listing style
- Title in `listing_language`: brand + item type + key feature + colour + size.
- Description in each of `description_languages`, in that order. Label every block after the first, e.g. "EN:".
- Factual bullets, no fluff, nothing the photos or the owner don't confirm.
