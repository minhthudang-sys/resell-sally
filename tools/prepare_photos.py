"""Convert an item's photos (HEIC, JPG, PNG) into upload-ready JPGs.

Usage: python tools/prepare_photos.py <source-folder> <item-folder>

Photos are rotated upright, resized to max 1600 px, and saved without metadata
(this removes GPS location). Output goes to <item-folder>/photos/ as 1.jpg, 2.jpg, ...
in alphabetical order of the source file names. Originals are not touched.
"""
import sys
from pathlib import Path

from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

register_heif_opener()
EXTS = {".heic", ".heif", ".jpg", ".jpeg", ".png", ".webp"}


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, item = Path(sys.argv[1]), Path(sys.argv[2])
    files = sorted(p for p in src.iterdir() if p.suffix.lower() in EXTS)
    if not files:
        sys.exit(f"No photos found in {src}")
    out = item / "photos"
    out.mkdir(parents=True, exist_ok=True)
    for i, f in enumerate(files, 1):
        with Image.open(f) as original:  # closed right away, so Windows can delete or move it
            im = ImageOps.exif_transpose(original)
            im.thumbnail((1600, 1600))
            target = out / f"{i}.jpg"
            im.convert("RGB").save(target, "JPEG", quality=88)
        print(f"{f.name} -> {target}")


if __name__ == "__main__":
    main()
