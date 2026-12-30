#!/usr/bin/env python3
"""Copy cat and dog photos from the Apple Photos "Favorites" album to the website.

Runs on Zhixin's Mac (see tools/README-photo-sync.md). Each run:
  1. reads the Photos library with osxphotos,
  2. picks favorited photos of Tofu, Mango or Moona that have no people in them other than Zhixin,
     and puts any photo it isn't sure about in the Photos album "Website - Check" for Zhixin to decide,
  3. saves a resized copy, with all metadata (GPS, camera, dates) stripped, to photos/pets/favorites/,
  4. adds it to the right pet's gallery page (or to "More favorite photos" on pets.html),
  5. removes photos that were un-favorited,
  6. rebuilds the translated pages, commits, and pushes to GitHub so the live site updates.

Zhixin's controls, all inside the Photos app:
  - album "Website - Approved": publish a photo from "Website - Check" anyway (it must still be a favorite)
  - albums "Website - Tofu", "Website - Mango", "Website - Moona": say which pet a photo shows
  - album "Website - Hide": never publish this photo; it comes off the site on the next run
  - un-favoriting a photo also takes it off the site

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
OTHER_PAGE = "pets.html"  # approved photos where Photos can't tell which pet it is
# How Zhixin is named in Photos' People & Pets (any of these, any case).
SELF_NAMES = {"zhixin", "zhixin wang", "me"}
ANIMAL_LABELS = {"cat", "cats", "kitten", "dog", "dogs", "puppy"}
PEOPLE_LABELS = {"people", "person", "adult", "child", "baby", "selfie", "crowd", "portrait"}
CHECK_ALBUM = "Website - Check"
APPROVED_ALBUM = "Website - Approved"
HIDE_ALBUM = "Website - Hide"
# Album "Website - Tofu" etc. also tells the sync which pet a photo shows.
PET_ALBUM_PREFIX = "Website - "
MAX_SIDE = 1600
START, END = "<!-- favorites:start -->", "<!-- favorites:end -->"


def lower(items):
    return {str(i).strip().lower() for i in items or [] if i}


def pet_of(page):
    return next((k for k, v in PETS.items() if v == page), None)


def classify(photo):
    """Return (decision, page, reason). decision is "publish", "check" or "skip"."""
    albums = set(photo.albums or [])
    if photo.hidden or photo.ismovie or photo.intrash or HIDE_ALBUM in albums:
        return "skip", None, "hidden"
    names = [str(n).strip().lower() for n in photo.persons or [] if n]
    labels, keywords = lower(photo.labels), lower(photo.keywords)
    pet_albums = {a.lower().removeprefix(PET_ALBUM_PREFIX.lower()) for a in albums
                  if a.lower().startswith(PET_ALBUM_PREFIX.lower())}
    pets = sorted((set(names) | keywords | pet_albums) & set(PETS))
    has_self = any(n in SELF_NAMES for n in names)
    strangers = [n for n in names if n not in PETS and n not in SELF_NAMES]  # includes "_unknown_" faces
    if not pets and not labels & ANIMAL_LABELS:
        return "skip", None, "not a pet photo"
    page = PETS[pets[0]] if pets else OTHER_PAGE
    doubts = []
    if not pets:
        doubts.append("Photos doesn't know which pet this is")
    if [n for n in strangers if n != "_unknown_"]:
        doubts.append("someone other than you is named in it")
    elif strangers:
        doubts.append("it has a face Photos hasn't named")
    elif labels & PEOPLE_LABELS and not has_self:
        doubts.append("it may have a person in it")
    if not doubts:
        return "publish", page, "ok"
    if APPROVED_ALBUM in albums:
        return "publish", page, "approved by you"
    return "check", page, "; ".join(doubts)


def notify(text):
    try:
        subprocess.run(["osascript", "-e", f'display notification {json.dumps(text)} with title "Website pet photos"'],
                       capture_output=True)
    except OSError:
        print(text)


def update_check_album(wanted_uuids):
    """Make the "Website - Check" album hold exactly the photos waiting for a decision."""
    import photoscript
    lib = photoscript.PhotosLibrary()
    album = lib.album(CHECK_ALBUM) or lib.create_album(CHECK_ALBUM)
    for name in (APPROVED_ALBUM, HIDE_ALBUM):
        if not lib.album(name):
            lib.create_album(name)
    current = {ph.uuid for ph in album.photos()}
    new = [u for u in wanted_uuids if u not in current]
    if new:
        album.add([photoscript.Photo(u) for u in new])
    stale = [u for u in current if u not in wanted_uuids]
    if stale:
        album.remove_by_id(stale)
    return new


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
    wanted, to_check = {}, {}
    for p in db.photos():
        if not p.favorite:
            continue
        decision, page, reason = classify(p)
        if decision == "publish":
            wanted[p.uuid] = (p, page)
        elif decision == "check":
            to_check[p.uuid] = (p, reason)

    added = [u for u in wanted if u not in manifest]
    removed = [u for u in manifest if u not in wanted]
    moved = [u for u in wanted if u in manifest and manifest[u]["page"] != wanted[u][1]]
    print(f"{len(wanted)} pet favorites to publish; {len(added)} new, {len(removed)} to take down, "
          f"{len(moved)} re-tagged; {len(to_check)} need your OK")
    if args.dry_run:
        for u in added:
            print("  + ", wanted[u][0].original_filename, "->", wanted[u][1])
        for u in removed:
            print("  - ", manifest[u]["file"])
        for u, (p, reason) in to_check.items():
            print("  ? ", p.original_filename, "-", reason)
        shown = [p for p, _ in wanted.values()] + [p for p, _ in to_check.values()]
        names = sorted({n for p in shown for n in p.persons if n != "_UNKNOWN_"})
        print("names Photos uses in these photos:", ", ".join(names) or "(none)")
        return

    try:
        new_checks = update_check_album(set(to_check))
        if new_checks:
            notify(f"{len(new_checks)} favorite pet photo(s) need your OK. See the album \"{CHECK_ALBUM}\" in Photos.")
    except Exception as e:  # Photos automation not allowed yet, etc. Publishing still goes ahead.
        print(f"could not update the {CHECK_ALBUM} album: {e}")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for u in removed:
        (OUT_DIR / manifest.pop(u)["file"]).unlink(missing_ok=True)
    for u in moved:
        p, page = wanted[u]
        manifest[u]["page"] = page
        manifest[u]["pet"] = pet_of(page)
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
                           "pet": pet_of(page),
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
    if removed or added:
        notify(f"Website updated: {len(added)} photo(s) added, {len(removed)} removed.")
    if not args.no_push:
        git("push", "-q")
        print("pushed; the site updates in a minute or two")


if __name__ == "__main__":
    main()
