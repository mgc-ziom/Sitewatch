# Employee Attendance & Overtime Policy – QR system

One QR code opens one web page. Employees pick a language and the policy types itself out in that language (a "Show full text" button skips the animation). No login, no app. There is no PDF download.

## What is in this folder

| File / folder | Purpose |
|---|---|
| `translations.json` | **The only file you edit.** All eight languages live here. |
| `assets/logo.png` | Company logo used on the page and the QR sheet. |
| `build.py` | Regenerates the web page from `translations.json`. Typing duration is `TYPING_MS` at the top of the file (6000 = 6 seconds). |
| `make_qr.py` | Regenerates the QR PNGs for any web address. |
| `dist/site/` | The finished website: a single `index.html`. Upload it to any web host. |
| `qr/qr-notice-board.png` | A4 print sheet (300 dpi) for the notice board. |
| `qr/qr-code.png` | Plain QR only, 3000 x 3000 px, for your own layouts. |

## Before you print: two things to confirm

1. **Open the link on a phone that is not signed in to Claude** (use a private/incognito tab) and check that the page opens. The page is published as a private Claude artifact; it must be shared so that anyone with the link can open it. If it asks for a login, host `dist/site/` on your own web space instead (see "Permanent hosting").
2. **Have each translation checked by a native speaker.** The translations were prepared by AI and are not marked as drafts on the page, so review them before relying on them.

## Updating the policy (the QR code never changes)

1. Open `translations.json`. Edit the English text first, then the same sentence in each language.
2. Increase `"version"` (for example `"1.1"`).
3. Run `python3 build.py`. This rewrites `dist/site/index.html`. Needs only Python 3.
4. Publish the new files to the **same address**:
   - Claude artifact: ask Claude to republish `dist/artifact-index.html` to the existing artifact. The address stays the same.
   - Your own web host: overwrite `index.html` with the new `dist/site/index.html`.
5. Do not reprint the QR code. It only holds the web address, not the policy text.

To add a ninth language, copy one language block in `translations.json`, change `code`, `name`, `native`, `dir` (`ltr` or `rtl`) and the text, and add a `showAll` label for the skip button. Rebuild with `python3 build.py`. If the language needs a special font on phones, add a line for it in `PAGE_CSS` in `build.py`.

## Permanent hosting (recommended)

A QR code is only as permanent as the address inside it.

- Best: put the site on an address your company controls (for example `policy.yourcompany.com`), or create a short redirect on your domain such as `yourcompany.com/attendance` and print **that** in the QR code. You can then move the site later without reprinting.
- Free static hosts also work (GitHub Pages, Cloudflare Pages, Netlify): upload the contents of `dist/site/`. There is no server code or database to maintain.
- To make a new QR code for a new address: `python3 make_qr.py "https://your-address"`. The script decodes its own output and prints whether it matches.

## Test checklist before printing

- Scan the printed sheet with an iPhone camera and an Android phone (camera app or Google Lens) at the distance used on the notice board.
- On each phone, tap all eight languages and watch the text type out; try the "Show full text" button once.
- Check that Arabic and Urdu read right-to-left, and that Hindi, Bengali, Nepali, Tamil and Sinhala show real letters (no empty boxes).

## Notes

- English is the authoritative text. The numbers 15 minutes, 4 late arrivals per month and the 25th-of-the-month overtime cut-off are written the same way (Latin digits) in every language.

- Theme colour is #0092C9. The typing animation plays only when an employee taps a language; the first page load shows the text at once, and phones set to reduce motion always show it at once.
