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
- A Vinted account. The Vinted site can show in English or German; the script notices which one
  (set `vinted_ui_language` to choose yourself). More languages can be added, see [locales/](locales/README.md).

Works on macOS, Windows and Linux. It's mostly used on macOS; CI checks the other two, but without a real
Vinted login.

## Setup

### macOS and Linux

```bash
git clone <this-repo-url> resell-sally
cd resell-sally
./setup.sh                    # creates .venv, installs requirements.txt, creates config.local.yaml
source .venv/bin/activate     # in every new terminal
```

### Windows

1. Install Python from [python.org](https://www.python.org/downloads/). In the installer, tick
   **Add python.exe to PATH**.
2. In Command Prompt:

   ```bat
   git clone <this-repo-url> resell-sally
   cd resell-sally
   setup.bat
   .venv\Scripts\activate
   ```

   Run `.venv\Scripts\activate` in every new Command Prompt. Without git, download the repo as a ZIP from
   GitHub and unpack it.

### Then, on every system

Edit `config.local.yaml`, which setup created from `config.example.yaml` and git ignores. It sets your
Vinted site, currency, listing languages, price tier, Chrome port and profile folder, and an optional
tracker sheet. Chrome is found automatically; set `chrome_path` only if it isn't.

You don't need `playwright install`: the script attaches to your own Chrome over its remote-debugging
port (CDP) instead of using a Playwright browser.

## Start Chrome and log in

```bash
./start-chrome.sh             # Windows: start-chrome.bat
```

This opens a separate Chrome window with its own profile. Log in to Vinted there yourself, once; the login
is remembered in that profile folder. The tools never see or ask for your password. If that window is
already open, the script says so and starts nothing.

The script waits up to 20 seconds for Chrome to open its debugging port and tells you if it didn't. On
macOS it opens Chrome the same way a double-click does. If an AI assistant runs it inside a sandbox (Codex
does by default), Chrome can't start; run the script yourself in a normal terminal instead.

While this window is open, any program on your computer can control it through the debugging port. Close
it when you're done, and don't use it for other accounts.

## Add an item

The commands below assume the virtual environment is active (see Setup).

1. Put the photos in `inbox/<item>/`: front, back, label, flaws.
2. Convert them to JPG. This also removes metadata such as GPS location:

   ```bash
   python tools/prepare_photos.py inbox/<item> items/<item>
   ```

3. Write `items/<item>/listing.json` (format below).
4. Check it, then fill the form:

   ```bash
   python tools/fill_listing.py items/<item> --check
   python tools/fill_listing.py items/<item>
   ```

5. Review the form in Chrome and click Upload. Move the folder to `sold/` once it sells.

### Upload is always a separate decision

Filling the form never clicks Upload. The `--upload` flag clicks it on a form that is already filled,
and is meant only for an item whose owner has just reviewed and approved it:

```bash
python tools/fill_listing.py items/<item> --upload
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
Vinted's own names, in English or German; they're translated for whichever language your site shows. [docs/upload-tool.md](docs/upload-tool.md) explains every field, and
[examples/example-item/](examples/example-item/) has a made-up item. It has no photos, so `--check`
reports them as missing.

## Use it with an AI assistant

The easiest way: open this folder in an AI coding assistant (Claude Code, Codex, Cursor and others) and
say "set me up". [CLAUDE.md](CLAUDE.md) (and [AGENTS.md](AGENTS.md) for other assistants) tells it to run
setup, ask for your Vinted site, languages and currency, open the Chrome window for you to log in, and
check everything works. After that, send it photos of an item and it drafts the listing, researches
prices, writes `listing.json` and fills the form, then stops for you to review.

### Getting photos to the assistant

- **Claude desktop or web app:** upload the photos in the chat. The assistant saves and converts them.
- **Assistants in a terminal:** an image pasted into the terminal is only shown to the assistant, not
  saved. Drag the photo files into the terminal instead, or save them into `inbox/<item>/` yourself.
- **Photos on your phone:** get them onto the computer first (AirDrop, iCloud Photos, Google Photos or a
  cable). iPhone HEIC photos are fine.

`tools/prepare_photos.py` turns them into upright JPGs and removes metadata such as GPS location.

Put personal preferences in `CLAUDE.local.md`, which is ignored by git. The whole process is in
[docs/vinted-resale-workflow.md](docs/vinted-resale-workflow.md), and Vinted know-how in
[docs/vinted-tips.md](docs/vinted-tips.md).

## Folders

| Path | What's in it |
| --- | --- |
| `inbox/` | New items: one subfolder of photos per item |
| `items/<item>/` | `listing.md`, `listing.json`, `photos/` |
| `sold/` | Item folders after the sale |
| `examples/` | A made-up item |
| `tools/` | `fill_listing.py`, `prepare_photos.py`, `start_chrome.py`, `setup.py`, `config.py`, `locales.py` |
| `docs/` | The workflow, the upload tool and Vinted tips |
| `locales/` | What the Vinted site calls each field in English and German |
| `tests/` | Unit tests: `python -m unittest discover -s tests` |

The contents of `inbox/`, `items/` and `sold/` are ignored by git, so your photos and prices stay on
your computer.

## License

MIT, see [LICENSE](LICENSE). The license covers this code only. Whether and how you automate your own
Vinted account is up to you and Vinted's terms (see the warning at the top).
