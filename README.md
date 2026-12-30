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

`tools/sync_pet_favorites.py` runs on Zhixin's Mac every 30 minutes and publishes cat and dog photos from the Apple Photos **Favorites** album:

- A photo goes on Tofu's, Mango's or Moona's page when Photos knows which pet it is (named in People & Pets, or given the pet's name as a keyword). Other cat and dog favorites go in "More favorite photos" on `pets.html`.
- Favorites with people in them (a named person, or Photos labels like "People" or "Adult") and hidden photos are skipped.
- Copies are resized to 1600 px and stripped of all metadata (location, camera, dates) before publishing.
- Un-favoriting a photo removes it from the site on the next run. Only photos the sync added (in `photos/pets/favorites/`, between the `favorites:start` / `favorites:end` markers) are ever touched.

Setup, once, on the Mac: `bash tools/install-photo-sync.sh`, then give the Python it prints Full Disk Access. Preview with `--dry-run`; turn off with `bash tools/install-photo-sync.sh --uninstall`. The log is `~/Library/Logs/zhixin-photo-sync.log`.
