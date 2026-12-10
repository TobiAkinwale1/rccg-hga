# RCCG Higher Ground Assembly — website

Static site built from `rccg_site_data/pages.json`. Open `index.html` in a browser, or upload the whole folder to any static host (Netlify, Cloudflare Pages, GitHub Pages).

## Before going live
- **Images** are loaded from the current site (rccghigherground.org/wp-content/uploads/...). Download them into `assets/img/` and update the URLs if the old site will go away.
- **Forms** (Contact, Prayer Request, Ask the Pastor, Salvation Story) are not connected yet. Add an `action="..."` to each `<form data-static-form>` pointing at a form service (e.g. Formspree / Netlify Forms).
- **Church email** was hidden by Cloudflare in the scrape, so it isn't shown. Add it to the footer and Contact page.
- **Teenagers' Ministry**: the old page reused the Women's Ministry text, so a placeholder line is used instead.

To regenerate after editing content: `python3 extract.py pages.json && python3 build.py` (scripts in `build/`).

## Interactive motion (assets/site.js — no libraries)
Hero headline line-by-line reveal, mouse spotlight and scroll parallax · live "Next service / Live now" countdown (Baltimore time; edit the `SVC` list in site.js if times change) · scroll-reactive marquee · scroll-filled statement text · count-up stats · staggered fade-ins · 3D tilt + glare on cards · magnetic buttons · custom cursor with labels (desktop only) · scroll progress bar · page fade transitions. All motion is turned off for visitors with "reduce motion" enabled.

## Instagram (@rccg_hga)
The homepage and Photo Gallery show the latest posts using Instagram's official embeds. The post IDs are in `IG_POSTS` at the top of `build/build.py` (the part after /p/ or /reel/ in a post link). To update: swap the IDs and re-run `python3 build.py`.
For a feed that updates itself automatically, sign the church account up for a free feed widget (e.g. Behold.so or LightWidget) and paste its snippet in place of the `ig_rail()` section.
Pastors' (@pastorayoolaolulana, @pastoroluremiolulana) and Reveille (@hga_reveille) accounts are linked on the Pastors and Ministries pages.
