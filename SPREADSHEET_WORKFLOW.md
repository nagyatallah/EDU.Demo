# Spreadsheet workflow for website copy

This keeps the existing page and component shapes. The spreadsheet becomes the easy place to edit text; a small local script safely updates only the selected translation strings in `index.html`.

## Set up the sheet

1. Create a Google Sheet and import `content/translations.csv` (File → Import → Upload). Keep the four columns in this order: `key`, `en`, `ar`, `tr`.
2. In the sheet, open Extensions → Apps Script, replace the editor contents with `spreadsheet/Code.gs`, and save. Reload the sheet. The **Website translations** menu will appear.
3. Enter or edit English copy in column B. The script drafts Arabic and Turkish with Google Sheets `GOOGLETRANSLATE`; review both drafts with a fluent speaker before publishing. You can replace a formula cell with reviewed text. Editing English later creates a new draft only where a translation cell is blank, so reviewed translations are not silently overwritten.
4. Add rows for additional page copy. Use the exact translation key already in `index.html` (for example `hero_h1`), or add a new key to all three locale dictionaries in the page before syncing it. Keys must be unique.
5. Export the sheet as a CSV (`File → Download → Comma-separated values`). Ensure the exported headers remain `key,en,ar,tr`, then place the exported file at `content/translations.csv`.
6. From the repository root, validate first, then apply:

   ```sh
   python3 tools/sync_translations.py --check content/translations.csv index.html
   python3 tools/sync_translations.py content/translations.csv index.html
   ```

7. Review the diff, run the site locally, and commit `index.html` and the reviewed CSV together. To revert, use Git. The script changes existing text values only; it does not rewrite markup, CSS, or the rest of the language dictionaries.

The CSV template contains a few navigation and call-to-action keys as examples. Keep only the rows you intend to change in an export, or add additional keys as needed. The sync script fails closed if a key is missing/duplicated in any locale, a translation is blank, the headers are wrong, or the source dictionary markers are absent.

## Translation quality and privacy

`GOOGLETRANSLATE` is a draft aid, not a guarantee of correct educational, visa, legal, or admissions terminology. Always review Arabic direction/layout and Turkish/Arabic wording before release. Do not enter student records, contact details, application documents, or other personal data into this copy sheet. The site source is public; treat all copy committed to it as public.

## Accessibility / interaction notes

The animated program strip can be hard to follow, especially on touch devices. The app should offer an explicit pause/reduced-motion option and preserve keyboard access; `prefers-reduced-motion` should disable continuous motion rather than merely shortening it. Keep focus-visible states, maintain sufficient text/background contrast, and test the mobile menu with keyboard and screen readers after any UI changes.
