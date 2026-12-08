# resell-sally

Prepare and fill in Vinted listings from a folder of photos. You keep one folder per item, write (or let
an AI assistant write) a `listing.json`, and a script fills Vinted's "Sell an item" form in your own
Chrome window. You review the form and decide on every upload.

> **Use at your own risk.** Vinted's terms discourage bots and automation, and using this could get
> your account restricted. Keep it slow, occasional and supervised. This project is not affiliated with or
> endorsed by Vinted.

## What you need

- Python 3.9 or newer
- Google Chrome
- A Vinted account, with the site language set to English (the script looks for the English field labels)

Built and used on macOS. On Linux, set `chrome_path` in your config; this is untested. `start-chrome.sh`
and `setup.sh` are bash scripts, so they don't run directly on Windows.

## Setup

```bash
git clone <this-repo-url> resell-sally
cd resell-sally
./setup.sh                                  # creates .venv and installs requirements.txt
cp config.example.yaml config.local.yaml    # then edit it
```

You don't need `playwright install`: the script attaches to your own Chrome over its remote-debugging
port (CDP) instead of using a Playwright browser.

`config.local.yaml` is ignored by git. It sets your Vinted site, currency, listing languages, price tier,
Chrome port and profile folder, and an optional tracker sheet. Without it, the defaults are used
(vinted.de, EUR).

## Start Chrome and log in

```bash
./start-chrome.sh
```

This opens a separate Chrome window with its own profile. Log in to Vinted there yourself, once; the login
is remembered in that profile folder. The tools never see or ask for your password.

While this window is open, any program on your computer can control it through the debugging port. Close
it when you're done, and don't use it for other accounts.

## Add an item

1. Put the photos in `inbox/<item>/`: front, back, label, flaws.
2. Convert them to JPG. This also removes metadata such as GPS location:

   ```bash
   .venv/bin/python tools/prepare_photos.py inbox/<item> items/<item>
   ```

3. Write `items/<item>/listing.json` (format below).
4. Check it, then fill the form:

   ```bash
   .venv/bin/python tools/fill_listing.py items/<item> --check
   .venv/bin/python tools/fill_listing.py items/<item>
   ```

5. Review the form in Chrome and click Upload. Move the folder to `sold/` once it sells.

### Upload is always a separate decision

Filling the form never clicks Upload. The `--upload` flag clicks it on a form that is already filled,
and is meant only for an item whose owner has just reviewed and approved it:

```bash
.venv/bin/python tools/fill_listing.py items/<item> --upload
```

## listing.json

```json
{
  "title": "Mustermarke Strickpullover V-Ausschnitt blau M",
  "description": "- Strickpullover mit V-Ausschnitt\n- Größe M",
  "category": {"search": "v-neck jumpers", "name": "V-neck jumpers", "path": "Women > Clothing > Jumpers & sweaters > Jumpers"},
  "brand": "No brand",
  "size": "M",
  "condition": "Good",
  "colours": ["Blue"],
  "materials": ["Cotton", "Nylon"],
  "price": 10,
  "parcel": "Medium",
  "photos": ["photos/1.jpg", "photos/2.jpg", "photos/3.jpg"]
}
```

`colours`, `materials` and `parcel` are optional. Category, size, condition, colour and material must match
Vinted's own names. [docs/upload-tool.md](docs/upload-tool.md) explains every field, and
[examples/example-item/](examples/example-item/) has a made-up item. It has no photos, so `--check`
reports them as missing.

## Use it with an AI assistant

[CLAUDE.md](CLAUDE.md) tells an assistant such as Claude Code how to work in this repo: read the photos,
draft the listing, research prices, write `listing.json`, fill the form, then stop. Open the folder in your
assistant and say "new items in the inbox". Put personal preferences in `CLAUDE.local.md`, which is ignored
by git. The whole process is in [docs/vinted-resale-workflow.md](docs/vinted-resale-workflow.md).

## Folders

| Path | What's in it |
| --- | --- |
| `inbox/` | New items: one subfolder of photos per item |
| `items/<item>/` | `listing.md`, `listing.json`, `photos/` |
| `sold/` | Item folders after the sale |
| `examples/` | A made-up item |
| `tools/` | `fill_listing.py`, `prepare_photos.py`, `config.py` |
| `docs/` | The workflow and the upload tool |

The contents of `inbox/`, `items/` and `sold/` are ignored by git, so your photos and prices stay on
your computer.

## License

There is no license file yet, so no reuse rights are granted by default.
