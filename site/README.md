# RCCG Higher Ground Assembly — website

Static site for RCCG Higher Ground Assembly, Baltimore. The HTML files in this folder, plus `assets/`, are what get published. Open `index.html` through a local web server (forms will not submit from a `file://` page).

## Pages

- `index.html` — home, including the next-service countdown
- `about.html` — our story
- `pastors.html` — Pastors Ayoola and Remi Olulana
- `services.html` — weekly gatherings
- `get-involved.html` — ministries and the sixteen departments
- `prayer.html` — prayer request form
- `contact.html` — contact form
- `give.html` — online giving (the button leaves the site for the church giving page)

The old WordPress site had separate Ask the Pastor and Salvation Story forms. This site does not. Someone new to faith can say so in the prayer form.

## How it deploys

GitHub Actions workflow `.github/workflows/pages.yml` publishes this folder to GitHub Pages:

- It runs on every push to `main` that changes `site/**` or the workflow file, and when someone starts it by hand (`workflow_dispatch`).
- The job copies `site/` into the Pages artifact, leaves out `site/build/` and this README, and adds `.nojekyll` so GitHub does not run Jekyll over the files.
- Page and image paths such as `assets/img/...` are relative to the site root. That is the root Pages serves, so those paths work on the live site.

## Forms

Contact and Prayer submit in the browser with `fetch` to [FormSubmit](https://formsubmit.co/) (`https://formsubmit.co/ajax/...`). `assets/site.js` handles both forms (`form[data-static-form]`).

What the visitor sees:

- They stay on the same page. These forms use AJAX, so FormSubmit's `_next` redirect is not used and there is no separate thank-you URL.
- On success, the line in the form's `data-thanks` attribute is shown under the button (Contact: "Thank you — we received your message and will be in touch soon." Prayer: "Thank you — we received your prayer request and will be praying with you.") and the fields clear.
- On failure, the status line asks them to try again or call the church office at 410-944-3323.
- A hidden `_honey` field is a honeypot. If it is filled in, the script drops the submission and does not call FormSubmit. Leave that field in the markup.

Each form also sends `_subject` (so the two forms are easy to tell apart), `_template` (`table`), and `_captcha` (`false`).

The church inbox is `admin@rccghigherground.org`. It is not printed on the Contact page or in the footer. It is not written into the HTML. While the alias below is empty, that address lives in one file, `assets/forms.js`, and `site.js` builds the FormSubmit URL from it. That file is public, so the address can still be read there until you replace it.

### What the owner needs to do to hide the address

FormSubmit will replace the address with a random alias (`https://formsubmit.co/<random-string>` and, for these forms, `https://formsubmit.co/ajax/<random-string>`). That string is in the activation email FormSubmit sends to the inbox. Do not invent one. A made-up value will make both forms fail.

1. If `admin@rccghigherground.org` has never confirmed FormSubmit, submit the Contact form once on the live site. FormSubmit emails that inbox a confirmation. Open it and confirm the address. Messages sent before confirmation are held and delivered after you confirm.
2. In that same confirmation email, copy the random alias (the line that tells you to use it in place of your email address). It is a long token, not an email address.
3. Edit `site/assets/forms.js`. Set `alias` to that token only — not a full URL, and not the email address. Then set `email` to `""` so the address is gone from the file.
4. Commit and push to `main`. Pages publishes `assets/forms.js` with the rest of the site. You do not need to rebuild the HTML.
5. Send one contact message and one prayer request, and confirm both arrive at the church inbox.

Until `alias` is filled in, leave `email` as it is. The forms keep posting to the working address.

`site/build/build.py` copies `site/assets/forms.js` into a regenerated tree. It does not put the address back into the page HTML.

## Images

Department photos and the two pastors' portraits are files in `assets/img/` (for example `assets/img/dept-reveille.jpg`, `assets/img/pastor-ayo-olulana.jpg`). They used to be loaded from the old WordPress site. The same files are kept in `build/img/` so a rebuild still includes them.

The five ministry photos (`assets/img/min-*.jpg`) are stored the same way. The current Get Involved page does not show them; the ministry tiles are text. `build/content.json` points at the local files so a rebuild does not restore the old URLs.

## Editing

- Service times for the homepage countdown: the `SVC` list in `assets/site.js`. The generator copies `build/site.js` over that file, so change both if you rebuild.
- Page copy is produced by `build/build.py` from `build/content.json`. From `site/build`, run `python3 extract.py ../../rccg_site_data/pages.json` and then `python3 build.py`. The generator writes a new tree to `site/build/site/` (the output folder is named `site` relative to the working directory). Review it and copy the pages you want to publish up into `site/`. Do not run `build.py` from the repository root.
- If `content.json` is regenerated from the old scrape, department and pastor image URLs may come back as remote WordPress upload links. `build.py` maps those filenames to the local files before writing HTML.
- Teenagers' Ministry: the scraped page reused the Women's Ministry text, so the live page uses the short line in `MIN_BLURB` inside `build.py`.
- Instagram (@rccg_hga): the homepage embed post IDs are `IG_POSTS` in `build/build.py` (the part after `/p/` or `/reel/` in a post link). Swap the IDs and rebuild to update them. Pastors' and Reveille accounts are linked from the Pastors and Get Involved pages.
