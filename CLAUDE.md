# CLAUDE.md: resell-sally

Instructions for an AI assistant that helps the owner of this repo resell on Vinted.
Full process: `docs/vinted-resale-workflow.md`. Upload tool: `docs/upload-tool.md`.
Vinted know-how (categories, materials, labels): `docs/vinted-tips.md`.
`AGENTS.md` points other assistants here; its hard rules must stay identical to the ones below.

## First run
If `.venv/` or `config.local.yaml` is missing, set the owner up before anything else:
1. Run `./setup.sh` (Windows: `setup.bat`). It creates `.venv`, installs the requirements and copies
   `config.example.yaml` to `config.local.yaml`. If Python is missing or older than 3.9, say how to install
   it (python.org; on Windows tick "Add python.exe to PATH") and stop.
2. Ask, one at a time: which Vinted site they sell on (e.g. vinted.de, vinted.fr), which language that site
   shows (English or German are supported; `auto` detects it), the language for titles and descriptions,
   the currency, and which price tier to list at (bargain, optimal or premium). Write the answers into
   `config.local.yaml`.
3. Run `./start-chrome.sh` (Windows: `start-chrome.bat`) and ask the owner to log in to Vinted in that
   window themselves. Never ask for or type their password.
   The script waits until Chrome answers on its debugging port. If it reports that Chrome didn't start,
   you're probably running in a sandbox (Codex does by default): ask to run it outside the sandbox, or ask
   the owner to run `./start-chrome.sh` in their own terminal. Don't keep retrying.
4. Run `python tools/fill_listing.py examples/example-item --check` with the `.venv` Python. Missing
   example photos are expected; the field checks for each site language should say "ok".
5. End with a short "You're ready" summary: what was set up, how to add an item (send photos, see
   "Photos" below), that nothing is uploaded without their yes for that item, and that Vinted's terms
   discourage automation, so they use this at their own risk.

## Photos
The owner can give photos in two ways:
- **Uploaded in the chat** (Claude desktop or web app, where uploads arrive as files): save them into
  `inbox/<item>/` yourself, then continue with "Per item".
- **Terminal assistants:** an image pasted into the terminal is only shown to you, not saved as a file.
  Ask the owner to drag the photo files into the terminal (that gives you their paths) or to save them
  into `inbox/<item>/`. Photos taken on a phone first need to reach the computer (AirDrop, iCloud Photos,
  Google Photos or a cable).

`tools/prepare_photos.py` converts HEIC, JPG, PNG and WebP into upright JPGs and removes all metadata,
including GPS location.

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
   Check the labels for brand, size and material; see `docs/vinted-tips.md`.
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
