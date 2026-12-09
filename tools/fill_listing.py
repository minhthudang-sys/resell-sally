"""Fill the Vinted "Sell an item" form from an item's listing.json.

Filling never clicks Upload; that is a separate --upload run.

Usage:
    python tools/fill_listing.py items/<item-folder>            fill the form
    python tools/fill_listing.py items/<item-folder> --check    only validate listing.json and photos
    python tools/fill_listing.py items/<item-folder> --upload   click Upload on the already-filled form
                                                                (only after the owner approved this item)

Options --site, --port and --ui-language override vinted_site, chrome_port and vinted_ui_language
from config.local.yaml. The site may show in any language in locales/ (English, German).

Before running: start Chrome with start-chrome.sh (Windows: start-chrome.bat) and make sure you are logged in to Vinted there.
The script opens a new tab, fills every field, saves a screenshot to the item folder,
and stops so you can review the form.
"""
import argparse
import json
import random
import re
import sys
import time
from pathlib import Path

from config import load_config
from locales import LANGUAGES, MissingTranslation, load_locale, localize

REQUIRED = ["title", "description", "category", "brand", "size", "condition", "price", "photos"]


def load_listing(item_dir: Path) -> dict:
    path = item_dir / "listing.json"
    if not path.exists():
        sys.exit(f"Missing {path}")
    listing = json.loads(path.read_text(encoding="utf-8"))
    missing = [k for k in REQUIRED if not listing.get(k)]
    if missing:
        sys.exit(f"listing.json is missing: {', '.join(missing)}")
    photos = [item_dir / p for p in listing["photos"]]
    absent = [str(p) for p in photos if not p.exists()]
    if absent:
        sys.exit("Photos not found:\n  " + "\n  ".join(absent))
    if len(photos) > 20:
        sys.exit("Vinted allows at most 20 photos")
    listing["_photo_paths"] = [str(p.resolve()) for p in photos]
    return listing


def pause():
    """Short human-like pause between steps, so the form has time to react."""
    time.sleep(random.uniform(0.6, 1.4))


def step(name, fn, problems):
    try:
        fn()
        print(f"  ok    {name}")
    except Exception as e:  # keep going: one stuck field shouldn't block the rest
        problems.append(name)
        print(f"  FAIL  {name}: {str(e).splitlines()[0]}")
    pause()


def pick_text(page, text):
    """Click the first visible option whose label is exactly `text`."""
    options = page.get_by_text(text, exact=True)
    for i in range(options.count()):
        opt = options.nth(i)
        if opt.is_visible():
            opt.click()
            return
    raise RuntimeError(f'no visible option "{text}"')


def open_dropdown(page, label):
    page.get_by_role("button", name=re.compile(rf"^{re.escape(label)}")).first.click()
    pause()


def fill_form(page, listing, lang):
    """Fill every field. Values in `listing` are translated into the site's language `lang` first."""
    problems = []
    form = localize(listing, lang)
    text = load_locale(lang)
    labels = text["labels"]

    def photos():
        page.set_input_files('[data-testid="add-photos-input"]', listing["_photo_paths"])
        page.wait_for_function(
            "n => document.querySelectorAll('[data-testid=\"media-upload-grid\"] img').length >= n",
            arg=len(listing["_photo_paths"]),
            timeout=60_000,
        )

    def title():
        page.fill('[data-testid="title--input"]', listing["title"])

    def description():
        page.fill('[data-testid="description--input"]', listing["description"])

    def category():
        cat = form["category"]
        page.click('[data-testid="catalog-select-dropdown-input"]')
        pause()
        page.fill("#catalog-search-input", cat["search"])
        pause()
        # Search results show the category name with its path underneath, e.g.
        # "Crop tops" / "Women > Clothing > Tops & t-shirts". Match both to avoid the wrong gender.
        cells = page.locator('[class*="Cell__cell"]').filter(has_text=cat["name"])
        if cat.get("path"):
            cells = cells.filter(has_text=cat["path"])
        cells.first.click()
        page.wait_for_function(
            "name => document.querySelector('[data-testid=\"catalog-select-dropdown-input--value\"]')"
            "?.textContent.trim() === name",
            arg=cat["name"],
            timeout=10_000,
        )

    def brand():
        open_dropdown(page, labels["brand"])
        page.get_by_placeholder(text["search_brands"]).fill(listing["brand"])
        pause()
        if form["brand"] == "No brand":
            pick_text(page, text["list_without_brand"])
            return
        page.get_by_role("radio", name=listing["brand"], exact=True).first.click()
        # Some brands open a "Proof of authenticity" popup that blocks the rest of the form.
        pause()
        popup_close = page.get_by_test_id("authenticity-modal--close-button")
        if popup_close.is_visible():
            popup_close.click()

    def size():
        open_dropdown(page, labels["size"])
        pick_text(page, form["size"])

    def condition():
        open_dropdown(page, labels["condition"])
        pick_text(page, form["condition"])

    def colours():
        open_dropdown(page, labels["colours"])
        for c in form["colours"][:2]:
            pick_text(page, c)
            pause()
        page.keyboard.press("Escape")

    def materials():
        open_dropdown(page, labels["material"])
        for m in form["materials"][:3]:
            pick_text(page, m)
            pause()
        page.keyboard.press("Escape")

    def price():
        field = page.locator('[data-testid="price-input--input"]')
        field.click()
        field.press("ControlOrMeta+A")
        field.press("Backspace")
        amount = f'{listing["price"]:.2f}'.replace(".00", "").replace(".", text.get("decimal_separator", "."))
        field.type(amount, delay=80)
        field.press("Tab")

    def parcel():
        pick_text(page, form["parcel"])

    steps = [("photos", photos), ("title", title), ("description", description), ("category", category),
             ("brand", brand), ("size", size), ("condition", condition)]
    if listing.get("colours"):
        steps.append(("colours", colours))
    if listing.get("materials"):
        steps.append(("materials", materials))
    steps.append(("price", price))
    if listing.get("parcel"):
        steps.append(("parcel size", parcel))

    for name, fn in steps:
        step(name, fn, problems)
    return problems


def click_upload(browser, listing):
    """Click Upload on the open, already-filled sell tab whose title matches. Only after the owner's yes for this item."""
    for ctx in browser.contexts:
        for page in ctx.pages:
            if "/items/new" not in page.url:
                continue
            field = page.locator('[data-testid="title--input"]')
            if field.count() and field.input_value() == listing["title"]:
                page.bring_to_front()
                page.click('[data-testid="upload-form-save-button"]')
                page.wait_for_url(lambda u: "/items/new" not in u, timeout=60_000)
                time.sleep(3)
                links = page.eval_on_selector_all(
                    'a[href*="/items/"]',
                    "as => [...new Set(as.map(a => a.href.split('?')[0]).filter(h => /\\/items\\/\\d+/.test(h)))]",
                )
                print(f"Uploaded. Now on: {page.url}")
                if links:
                    print(f"Newest item link: {links[0]}")
                return
    sys.exit("No filled sell form with this title is open. Run the fill step first.")


def main():
    config = load_config()
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False
    )
    parser.add_argument("item", help="item folder, or just its name inside items_dir")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="only validate listing.json and photos")
    mode.add_argument("--upload", action="store_true", help="click Upload on the already-filled form")
    parser.add_argument("--site", default=config["vinted_site"], help="Vinted site (now: %(default)s)")
    parser.add_argument("--port", default=config["chrome_port"], type=int, help="Chrome port (now: %(default)s)")
    parser.add_argument("--ui-language", default=config["vinted_ui_language"], choices=["auto"] + LANGUAGES,
                        help="language the Vinted site shows; auto reads it from the page (now: %(default)s)")
    args = parser.parse_args()

    item_dir = Path(args.item)
    if not item_dir.exists():
        item_dir = Path(config["items_dir"]) / args.item
    listing = load_listing(item_dir)
    print(f'Listing: {listing["title"]} | {config["currency"]} {listing["price"]} | {len(listing["_photo_paths"])} photos')
    if args.check:
        langs = LANGUAGES if args.ui_language == "auto" else [args.ui_language]
        failed = []
        for lang in langs:
            try:
                localize(listing, lang)
                print(f"  {lang}: ok")
            except MissingTranslation as e:
                failed.append(lang)
                print(f"  {lang}: {e}")
        if args.ui_language != "auto" and failed:
            sys.exit("listing.json can't be filled in on a site in this language yet.")
        print("listing.json and photos look fine." + (" Some site languages need the fixes above." if failed else ""))
        return

    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        try:
            browser = p.chromium.connect_over_cdp(f"http://127.0.0.1:{args.port}")
        except Exception:
            sys.exit(f"Can't reach Chrome on port {args.port}. Start it first with start-chrome.sh "
                     "(Windows: start-chrome.bat). If Chrome is open, check in your own terminal with "
                     f"curl http://127.0.0.1:{args.port}/json/version; if that works, the assistant's sandbox is "
                     "blocking network access (see AGENTS.md).")
        if args.upload:
            click_upload(browser, listing)
            return
        page = browser.contexts[0].new_page()
        page.goto(f"{args.site.rstrip('/')}/items/new", wait_until="domcontentloaded")
        try:
            page.wait_for_selector('[data-testid="title--input"]', timeout=20_000)
        except Exception:
            sys.exit(f"The sell form didn't load. Are you logged in to {args.site} in that Chrome window?")
        pause()

        lang = args.ui_language
        if lang == "auto":
            lang = page.evaluate("document.documentElement.lang").split("-")[0].lower()
            if lang not in LANGUAGES:
                sys.exit(f'The Vinted site shows in "{lang}", which is not supported yet. Supported: '
                         f'{", ".join(LANGUAGES)}. See locales/README.md to add it.')
        try:
            localize(listing, lang)
        except MissingTranslation as e:
            sys.exit(str(e))

        print(f"Filling the form (site language: {lang}):")
        problems = fill_form(page, listing, lang)

        page.locator('[data-testid="title--input"]').scroll_into_view_if_needed()
        shot = item_dir / "form-filled.png"
        page.screenshot(path=str(shot), full_page=True)
        print(f"Screenshot: {shot}")
        if problems:
            print("Fill these in by hand: " + ", ".join(problems))
        print("Done. Review the form in Chrome and click Upload yourself.")
        # Leave the tab open: exiting disconnects from Chrome without closing your window.


if __name__ == "__main__":
    main()
