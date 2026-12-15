# Nanda Rani — Academic website

**Current release: Version 5.** The navigation uses “Updates” (the existing `news.html` URL is retained). Publications are unified in reverse chronological order, with type and year filters, text search and batches of ten. All records remain available without JavaScript. Patents are displayed separately from scholarly papers and the US grant for adaptive deception orchestration is linked to the official USPTO record. Activities and teaching use compact responsive category panels. Research pages place resource links with the relevant papers.


An editorial-style, responsive academic website built as six static HTML pages. It is not tailored to a job application or any particular institution. No frontend framework, package manager, external font, CDN, or runtime service is required. The original custom domain (`www.nandarani.in`) is preserved.

## Preview the website

Extract the ZIP and open the extracted `nandarani-editorial` directory. The generated `index.html`, `research.html`, `publications.html`, `teaching.html`, `activities.html`, and `news.html` are ready to use. You can open `index.html` directly in your browser. For the most reliable experience, including clipboard support, start a local server from the website directory:

```sh
python3 -m http.server 8000
```

Open <http://localhost:8000/>. Stop the server with Ctrl+C.

## Edit and regenerate

Python 3.9 or later is required only for rebuilding and static tests. There are no additional Python packages to install.

| File | Purpose |
| --- | --- |
| `data/profile.json` | Name, position, affiliation, photograph, biography, contact, selected publications and honors, optional CV |
| `data/research.json` | Three research themes, topics, representative publication IDs |
| `data/publications.json` | Publication titles, full author lists, venue, year, status, links, original BibTeX |
| `data/patents.json` | Patent titles, inventors, application and grant details; `short_title`, `india_grant_number` and optional `us_grant_number` drive the homepage patent summary |
| `data/news.json` | Dated announcements (ISO dates `YYYY-MM-DD`); optional `summary_html` for the homepage |
| `data/teaching.json` | Instructor, TA and training records |
| `data/honors.json` | Honors and fellowships |
| `data/service.json` | Academic and artifact evaluation committee service and peer review |
| `data/talks.json` | Talks, panel appearances, presentations |
| `data/activities.json` | Academic event organization and outreach |
| `templates/base.html` | Shared HTML document and navigation |
| `build.py` | Static page generator; page layout and components |
| `assets/css/style.css` | Visual design and responsive layouts |
| `assets/js/site.js` | Citation copy enhancement and old bookmark compatibility |
| `tests/check_site.py` | Local links, anchors, metadata structure and BibTeX checks |

Edit the relevant JSON file, then run:

```sh
python3 build.py
python3 tests/check_site.py
```

Commit the generated HTML, sitemap and robots file together with the source changes. The HTML pages are generated files; direct edits will be overwritten by `build.py`.

### Add a publication

Copy an existing object in `data/publications.json` and change its fields. Set `id` to a unique, stable identifier, e.g. the BibTeX key. Use a category of `Journals / Transactions`, `Conferences` or `Book Chapters` and a status of `published`, `accepted`, `preprint` or `announcement`. The `authors_html` field supports trusted inline HTML, such as `<strong>NANDA RANI</strong>` and `<sup>*</sup>`; use HTML entities such as `&amp;` where needed. `authors` is the plain text form. `links` contains objects with `label` and `url` (e.g. Paper, Code, Data, or Code & Dataset). Store the citation as a JSON string in `bibtex`. Update the selected publication IDs in `profile.json` and representative work IDs in `research.json` only if desired. Set `equal_contribution` to true only where applicable.

The builder deliberately accepts trusted local HTML fields for legacy formatting and links; do not populate them from untrusted external input. The original venue text is kept in `source_venue` for migration reference; it is not shown when a preprint is displayed. Note that all files in a root-published repository may be public, including JSON. Remove any private notes before publishing. Do not include unpublished confidential manuscripts, private CV data, or reviewer information.

### Add an update

Append an object to `data/news.json` containing `date` and `html`. Use a unique date per entry (combine announcements on the same date into one entry); the date is also its stable anchor. The homepage shows the latest four entries automatically and the archive shows all entries, grouped by year.

### Add a CV

No CV was supplied. There is deliberately no dead or placeholder CV link. Create a `documents` directory, copy in a public-facing `CV.pdf`, and change `"cv": null` to `"cv": "documents/CV.pdf"` in `data/profile.json`. Run the build and tests. The CV link will appear in the navigation, profile links and footer automatically. A public HTTPS URL is also supported.

### Change affiliation

Update position, affiliation, affiliation URL, bio, contact address and email in `data/profile.json`. This also updates structured metadata. Update the research themes and announcements as appropriate; no template change is needed.

## Deploy on GitHub Pages

The ZIP includes all generated pages and static resources. You do not need GitHub Actions or a build step on the server.

1. Back up your existing website repository or create a branch for reviewing the redesign.
2. Copy the **contents** of the extracted `nandarani-editorial` directory into the repository's existing publishing directory (typically the root of `main`). Do not copy the outer directory as another level. Include `.nojekyll` and `CNAME` (hidden files may not be visible in Finder).
3. Remove or archive the previous `style.css` and `script.js` from the publishing directory; the new pages use `assets/css/style.css` and `assets/js/site.js`. Existing unused images can remain if desired. Do not remove `.git` or unrelated repository configuration.
4. From the repository directory, review the changes and commit:

   ```sh
   git status
   git add -A
   git commit -m "Redesign academic website"
   git push
   ```

5. In GitHub, check **Settings → Pages**. Keep the existing publishing source if already configured. For root deployment, use **Deploy from a branch → main → /(root)** (or the branch already used by your site). Keep the existing custom domain `www.nandarani.in` and HTTPS configuration; no DNS change is required if the domain is already working.
6. After GitHub completes deployment, open <https://www.nandarani.in/>. Check the home page, navigation, publication links, citation controls, and mobile layout. The sitemap is available at `/sitemap.xml`. The old homepage section bookmarks are redirected to new pages by JavaScript, and the footer-area links provide fallback navigation without JavaScript.

If you publish from a `/docs` directory or another branch, place the generated files, assets, images, `CNAME` and `.nojekyll` in that configured source instead. The source and JSON may be kept separately, provided all required generated files are published.

## Migration decisions and review checklist

- Source of truth: the uploaded July 2026 website ZIP, not external searches or inferred new achievements. Current affiliation, address, email, awards and status should be reviewed before deployment; newer appointments were not assumed.
- All 20 original publication records and their exact BibTeX entries were migrated. The malformed ransomware survey HTML and duplicate citation IDs were repaired. The AAAI paper's display year is 2026, the stated conference year; the original 2025 BibTeX and source year are retained.
- The ESORICS 2026 acceptance announcement is included as an explicitly incomplete additional publication entry. Authors, BibTeX and a paper URL were not supplied. Replace it with the complete citation when available.
- Four preprints outside the book-chapter section are separated from published papers; old under-review destinations are not shown on the rendered pages. Their source text is retained in JSON. The book-chapter entry retains its preprint status.
- The source patent name differs slightly between its announcement and patent record. Both were retained as supplied; verify the official title separately.
- All 53 distinct active external URLs, 3 patents, 8 announcements, 4 honors, 14 teaching entries, 7 talks, 7 peer-review entries and 5 organizational activities were migrated. Links were checked for preservation, not remote availability.
- Research themes and homepage publication selections are editorial groupings based on existing work, not new achievements. Old commented-out material and unused images were intentionally not reactivated. The original upload remains the archive for those materials.
- No application-specific course wish list, research plan, teaching statement, or promotional metrics were added.
- Static tests passed: internal links and fragments, unique IDs, all supplied BibTeX entries, and all original active external links. Browser previews were rendered in Chromium at five viewport widths; testing hosted navigation and on real devices remains necessary. The site includes CSS breakpoints, native disclosure controls, visible keyboard focus, a skip link, semantic headings, image alternative text, canonical metadata, structured data and a sitemap; this is not a formal accessibility certification.

## Editorial redesign notes

The homepage has a compact NR monogram, a single prominent name, recent news beside the biography on desktop, and compact, equally weighted patent and fellowship sections. The homepage avoids oversized numerical counters, promotional banners and decorative award treatments. On narrow screens the two latest news items are shown on the homepage, with all eight accessible in the archive. Patent grant status is derived from `india_grant_number` values; use `null` for an application only. The original full patent descriptions and inventor lists remain on Publications.

The six pages were rendered in Chromium with the local CSS and portrait inlined for visual inspection, at widths of 320, 390, 768, 1024 and 1440 pixels; none exhibited horizontal overflow. Direct local file navigation was restricted by the test environment, so hosted navigation and clipboard functionality still require local verification. Static link and citation integrity checks passed.

### Version 4 — academic detail and contact icons

The homepage presents patents as a compact invention register with explicit Indian grant/application status and US filing notes. Selected fellowships are displayed in a timeline ordered by start year. Contact links use inline SVG icons and visible labels, accessible names, and keyboard focus styling. No external icon libraries or fonts are needed. Academic content and URLs are unchanged from Version 3. The full patent and honors records remain on their dedicated pages.


### Version 5 — unified publications and compact academic pages

- Updated the US patent status using the official grant record, US 12,719,928 B2 (25 August 2026), including the original provisional number and the subsequent non-provisional application number. Added a dated update. Other patent records remain as supplied.
- Removed the generic header caption. Renamed News to Updates without changing the existing filename or URL.
- Unified publication listing with category, year and text filtering; the Show more control reveals another ten records. Deep links reveal the relevant paper even if initially outside the visible batch. With JavaScript disabled, all papers remain visible.
- Replaced repetitive research motifs and separate resources list with concise research prose and publication-level links. Reorganized activities and teaching as responsive group panels.
- Tested all six pages in Chromium at 320, 390, 768, 1024 and 1440 pixels using in-memory HTML with embedded assets. Publication filters, search, Show more, deep links, native citation expansion and no-JavaScript fallback passed. Direct hosted navigation and clipboard support still require local/hosted verification.
- All 53 original external URLs and 20 supplied BibTeX entries remain. The original source affiliation and contact details are unchanged.

### Version 6: compact panels and academic icons

- Activities and Teaching use independently scrollable record panels. Each content area has a responsive maximum height; shorter lists do not acquire a scrollbar. The headings stay visible while the records scroll. When a list overflows, visitors can use **Show full list** to expand it or return to its compact state. All records remain in static HTML, and print styles reveal complete lists.
- Restored the three original research motifs on Home and Research. Added self-contained outline icons to navigation, academic section headings, and paper/code/data/citation actions, while keeping readable text labels. No external icon package is required.
- All academic records, patent information, and publication filtering from v5 are unchanged. Edit the same JSON files and run `python3 build.py` to regenerate the pages.
