# Zhixin Wang, PhD

Personal website, hosted on GitHub Pages. Plain HTML and CSS, no build step.

## Pages

- `index.html`: Home (intro, highlights, links to every page)
- `career.html`: Experience, education, skills, languages
- `research.html`: Research focus, publications, honors, certifications
- `cooking.html`: Cooking and baking
- `pets.html`: Pets
- `styles.css`: Shared styling, with automatic light and dark themes
- `bunny.svg`: The bunny mascot used in the header, home page, and footer

Each page repeats the same header and footer, so a new page or nav link needs adding to every file.

## Languages

The English pages in the root are the source. French, Spanish and Chinese copies live in `fr/`, `es/` and `zh/` and are generated, so don't edit them by hand. After changing an English page:

1. Add any new or changed text, with its translations, to `i18n/translations.py`.
2. Run `python3 i18n/build.py` from the repo root. It refreshes the language switcher and rewrites the translated pages, and warns about any text it couldn't translate.

## Photos

Put images in a `photos/` folder and swap a placeholder such as `<div class="photo">…</div>` for `<div class="photo"><img src="photos/cat.jpg" alt="…"></div>`. The home page portrait works the same way with `<div class="portrait">`.

Each pet has its own photo page (`pet-tofu.html`, `pet-mango.html`, `pet-moona.html`, `pet-flock.html`). To add a photo, put it in `photos/pets/` and add another `<img>` line inside `<div class="gallery">`, then run `python3 i18n/build.py`.

## Publishing

In the repository's **Settings → Pages**, set **Source** to "Deploy from a branch", branch `main`, folder `/ (root)`.

The site uses the custom domain **itszhixinwang.com** (see `CNAME`). Its DNS is managed in Cloudflare and must point at GitHub Pages with "DNS only" records.

## Favorite pet photos (automatic)

`tools/sync_pet_favorites.py` runs on Zhixin's Mac every 30 minutes and publishes pet photos from the Apple Photos **Favorites** album:

- A favorite goes on Tofu's, Mango's or Moona's page only when the sync knows which pet it is: named in People & Pets, given the pet's name as a keyword, or put in the album **Website - Tofu** (or **- Mango**, **- Moona**).
- Zhixin may be in the photo (named "Zhixin" in People & Pets; see `SELF_NAMES`). Nobody else may.
- When in doubt (the pet isn't named, someone else is named, there's an unnamed face, or Photos sees a person who isn't named Zhixin), the photo isn't published. It goes in the Photos album **Website - Check**, and a Mac notification says so.
- To publish a photo from that album anyway, add it to the album **Website - Approved**.
- To take any photo off the site, add it to the album **Website - Hide**, or un-favorite it. It's removed on the next run.
- Hidden photos are never published. Copies are resized to 1600 px and stripped of all metadata (location, camera, dates).
- Only photos the sync added (in `photos/pets/favorites/`, between the `favorites:start` / `favorites:end` markers) are ever touched.

Setup on the Mac (needs Python 3.10+ and a GitHub sign-in that can push):

1. `bash tools/install-photo-sync.sh` sets everything up and shows a preview. It publishes nothing.
2. Give the Python it prints Full Disk Access (System Settings > Privacy & Security).
3. `bash tools/install-photo-sync.sh --start` turns on the 30-minute sync. `--stop` turns it off. The log is `~/Library/Logs/zhixin-photo-sync.log`.
