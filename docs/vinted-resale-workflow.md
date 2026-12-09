# Vinted resale workflow

An AI assistant does the prep work for each item. You, the owner, make every final call: uploading,
sending replies, shipping. Site, languages, currency and price tier come from `config.local.yaml`.

## Flow

| # | Who | Step |
| --- | --- | --- |
| 1 | Owner | Put photos in `inbox/<item>/` |
| 2 | Assistant | Draft the listing (title, bullets, size, condition, material, measurements) |
| 3 | Assistant | Research the price: bargain, optimal, premium, minimum |
| 4 | Assistant | Fill the Vinted "Sell an item" form, then stop |
| 5 | Owner | Review and click Upload |
| 6 | Assistant | Update the tracker; later draft replies, offers, price drops |
| 7 | Owner | Approve anything sent; pack and ship |

## Step 1: Photos in

One folder per item in `inbox/`:

- Front
- Back
- Label (brand, size, material)
- Close-ups of any flaws
- Optional: tape measure across the item
- Optional: `notes.txt` for things photos don't show

## Step 2: Listing draft

| Field | What goes in |
| --- | --- |
| Title | In `listing_language`: brand + item type + key feature + colour + size, in words local buyers search for |
| Description | Bullets in each of `description_languages`, in that order |
| Category | Vinted category path |
| Brand, size | From the label |
| Condition | One of Vinted's levels, from "New with tags" to "Satisfactory" |
| Flaws | Each issue named plainly, with its photo |
| Material | From the care label |
| Measurements (optional) | Waist, total length, inseam, shoulder width, pit to pit, in cm, measured flat |

Style: factual, bullet points, no fluff.

Keyword research: look at how similar items with many favourites are titled on your Vinted site, and
reuse the words buyers search for (local item types, style words like "oversize", "vintage", "Y2K").

The draft is saved as `items/<item>/listing.md`, next to the item's `photos/`.

## Step 3: Pricing

Search Vinted for the same brand, category, size range and condition. Give four numbers:

| Price | Meaning |
| --- | --- |
| Bargain | Priced to sell within days |
| Optimal | Middle of comparable listings |
| Premium | Top of the range, for great condition or a sought-after brand |
| Minimum | Floor for offers and price drops |

Set the tier to list at with `price_tier` in your config. Each price lists the comparable items it is
based on. Buyers pay the buyer protection fee on top; the seller receives the listed price.

## Step 4: Publishing

- The assistant writes `listing.json`; `tools/fill_listing.py` fills every field, photos included, in the
  Chrome window from `start-chrome.sh` or `start-chrome.bat` (see [upload-tool.md](upload-tool.md)).
- The owner checks the form and clicks Upload.
- The assistant may run `--upload` only after the owner says yes for that specific item. Vinted's terms
  discourage automation, so a person decides on every upload.
- The assistant never signs out, changes settings or deletes listings.

## Step 5: After the listing is live

| Task | Assistant | Owner |
| --- | --- | --- |
| Tracker | Keeps one row per item | Glances at it |
| Buyer messages | Drafts a reply in the buyer's language | Approves before sending |
| Offers | Recommends accept, counter or decline, never below the minimum | Approves the response |
| Price drops | Suggests a drop for items with few views or favourites | Approves the new price |
| Shipping | Reminds when an item sells, explains label and drop-off | Packs and drops off |

The tracker is optional: a Google Sheet set with `tracker_sheet_id`. Suggested columns: Item, Folder, Brand,
Category, Size, Condition, Listed date, Listed price, Minimum price, Status, Views, Favourites, Sold date,
Sold price, Vinted link, Notes.
