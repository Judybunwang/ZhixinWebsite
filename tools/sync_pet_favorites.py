#!/usr/bin/env python3
"""Copy cat and dog photos from the Apple Photos "Favorites" album to the website.

Runs on Zhixin's Mac (see tools/README-photo-sync.md). Each run:
  1. reads the Photos library with osxphotos,
  2. picks favorited photos that show a cat or dog and no people,
  3. saves a resized copy, with all metadata (GPS, camera, dates) stripped, to photos/pets/favorites/,
  4. adds it to the right pet's gallery page (or to "More favorite photos" on pets.html),
  5. removes photos that were un-favorited,
  6. rebuilds the translated pages, commits, and pushes to GitHub so the live site updates.

Only photos this script added are ever removed; hand-added photos are never touched.
Use --dry-run to see what would change without writing anything.
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "photos" / "pets" / "favorites"
MANIFEST = OUT_DIR / "manifest.json"

# Pet name (as named in Photos' People & Pets, or as a keyword) -> gallery page.
PETS = {
    "tofu": "pet-tofu.html",
    "mango": "pet-mango.html",
    "moona": "pet-moona.html",
}
OTHER_PAGE = "pets.html"  # cats and dogs Photos hasn't been told the name of
ANIMAL_LABELS = {"cat", "cats", "kitten", "dog", "dogs", "puppy"}
# Never publish a favorite that Photos thinks has people in it.
PEOPLE_LABELS = {"people", "person", "adult", "child", "baby", "selfie", "crowd", "portrait"}
MAX_SIDE = 1600
START, END = "<!-- favorites:start -->", "<!-- favorites:end -->"


def lower(items):
    return {str(i).strip().lower() for i in items or [] if i}


def classify(photo):
    """Return the page a photo belongs on, or None to skip it."""
    if photo.hidden or photo.ismovie or photo.intrash:
        return None
    persons = lower(photo.persons) - {"_unknown_"}
    labels = lower(photo.labels)
    keywords = lower(photo.keywords)
    if labels & PEOPLE_LABELS:
        return None
    if persons - set(PETS):  # a named person (not one of the pets) is in it
        return None
    named = sorted((persons | keywords) & set(PETS))
    if named:
        return PETS[named[0]]
    if labels & ANIMAL_LABELS:
        return OTHER_PAGE
    return None


def original_file(photo, tmp):
    """Path to the full-size image, downloading it from iCloud if needed."""
    path = photo.path_edited or photo.path
    if path and Path(path).exists():
        return Path(path)
    got = photo.export(tmp, use_photos_export=True, edited=photo.hasadjustments)
    return Path(got[0]) if got else None


def save_web_copy(src, dest):
    from PIL import Image, ImageOps
    from pillow_heif import register_heif_opener
    register_heif_opener()
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        im.thumbnail((MAX_SIDE, MAX_SIDE))
        im.save(dest, "JPEG", quality=85, optimize=True, progressive=True)  # no exif= : metadata dropped
        return im.size


def img_tag(entry, page):
    alt = entry["pet"].title() if entry["pet"] else "One of my pets"
    return (f'        <img src="photos/pets/favorites/{entry["file"]}" alt="{alt}" '
            f'width="{entry["w"]}" height="{entry["h"]}" loading="lazy">')


def write_gallery(page, entries):
    path = ROOT / page
    src = path.read_text()
    body = "\n".join(img_tag(e, page) for e in entries)
    new = re.sub(re.escape(START) + r".*?" + re.escape(END),
                 START + ("\n" + body + "\n        " if body else "") + END, src, flags=re.S)
    if page == OTHER_PAGE:  # show the "More favorite photos" section only when it has photos
        new = re.sub(r'<section class="section container narrow" id="favorites"( hidden)?>',
                     '<section class="section container narrow" id="favorites"' + ("" if entries else " hidden") + ">", new)
    if new != src:
        path.write_text(new)
        return True
    return False


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True, text=True).stdout


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry-run", action="store_true", help="show changes, write nothing")
    ap.add_argument("--no-push", action="store_true", help="commit locally but don't push")
    args = ap.parse_args()

    import osxphotos

    if not args.dry_run and not args.no_push:
        git("pull", "--ff-only", "--quiet")

    manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    db = osxphotos.PhotosDB()
    wanted = {}
    for p in db.photos():
        if p.favorite:
            page = classify(p)
            if page:
                wanted[p.uuid] = (p, page)

    added = [u for u in wanted if u not in manifest]
    removed = [u for u in manifest if u not in wanted]
    moved = [u for u in wanted if u in manifest and manifest[u]["page"] != wanted[u][1]]
    print(f"{len(wanted)} favorite cat/dog photos; {len(added)} new, {len(removed)} un-favorited, {len(moved)} re-tagged")
    if args.dry_run:
        for u in added:
            print("  + ", wanted[u][0].original_filename, "->", wanted[u][1])
        for u in removed:
            print("  - ", manifest[u]["file"])
        return

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for u in removed:
        (OUT_DIR / manifest.pop(u)["file"]).unlink(missing_ok=True)
    for u in moved:
        p, page = wanted[u]
        manifest[u]["page"] = page
        manifest[u]["pet"] = next((k for k, v in PETS.items() if v == page), None)
    with tempfile.TemporaryDirectory() as tmp:
        for u in added:
            p, page = wanted[u]
            src = original_file(p, tmp)
            if not src:
                print(f"  could not get the file for {p.original_filename}, will retry next run")
                continue
            name = f"{u[:8].lower()}.jpg"
            w, h = save_web_copy(src, OUT_DIR / name)
            manifest[u] = {"file": name, "page": page, "w": w, "h": h,
                           "pet": next((k for k, v in PETS.items() if v == page), None),
                           "date": p.date.isoformat()}
    MANIFEST.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")

    for page in [*PETS.values(), OTHER_PAGE]:
        entries = sorted((e for e in manifest.values() if e["page"] == page), key=lambda e: e["date"], reverse=True)
        write_gallery(page, entries)

    subprocess.run([sys.executable, str(ROOT / "i18n" / "build.py")], check=True, cwd=ROOT, capture_output=True)
    git("add", "-A", "photos/pets/favorites", "*.html", "fr", "es", "zh")
    if not git("diff", "--cached", "--name-only"):
        print("no changes")
        return
    git("commit", "-q", "-m", f"Sync favorite pet photos (+{len(added)} / -{len(removed)})")
    if not args.no_push:
        git("push", "-q")
        print("pushed; the site updates in a minute or two")


if __name__ == "__main__":
    main()
