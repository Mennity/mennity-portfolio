# Frontend Demo Portfolio (free to host)

Five practice projects for a Vue.js / JavaScript / Python freelancer profile. The browser demos are **single HTML files** using the Vue 3 CDN build, so there is no npm install and no build step. The Python tool is a single file using only the standard library.

## Files

| File | What it shows |
|---|---|
| `index.html` | Simple landing page linking all projects |
| `demo-1-task-board.html` | Vue 3 Composition API, a reusable child component, props + emits, `computed` filters, `localStorage` persistence |
| `demo-2-api-explorer.html` | `fetch` to a free public REST API, loading skeletons, error handling, responsive card grid, offline fallback data |
| `demo-3-responsive-fix.html` | Before/after mobile overflow bug with the exact CSS fixes explained |
| `demo-4-admin-dashboard.html` | Client-style admin inbox: search / filter / pagination, CRUD forms on live REST data (JSONPlaceholder), and an on-device "AI insight" panel (heuristic word-frequency + sentiment, swappable for an LLM call) |
| `python-report-tool/` | Single-file Python CLI: messy orders CSV in → cleaned CSV + rejected-rows CSV + `report.txt` out. Pure stdlib, no installs, no network |

## 1. Preview locally

- Demos: double-click any `demo-*.html` in Edge/Chrome. You need an internet connection for the Vue CDN and the live APIs. If an API cannot be reached, the page shows cached/sample data and says so.
- Python tool: `python python-report-tool\orders_report.py python-report-tool\sample_orders.csv` (Python 3.8+, nothing to install).

## 2. Publish for free (GitHub Pages)

1. The repository already exists at https://github.com/Mennity/mennity-portfolio.
2. Repository: `Mennity/mennity-portfolio` (public).
3. All files are committed to the `main` branch; GitHub Pages is enabled from `main` / `(root)`.
4. Your site: `https://mennity.github.io/mennity-portfolio/`
5. Demo links:
   - `https://mennity.github.io/mennity-portfolio/demo-1-task-board.html`
   - `https://mennity.github.io/mennity-portfolio/demo-2-api-explorer.html`
   - `https://mennity.github.io/mennity-portfolio/demo-3-responsive-fix.html`
   - `https://mennity.github.io/mennity-portfolio/demo-4-admin-dashboard.html`
   - `https://mennity.github.io/mennity-portfolio/python-report-tool/` (renders the tool's README)

## 3. Portfolio item copy (paste into Freelancer)

Be honest: label these as **practice / demo projects**, not paid client work. Clients accept demos from new freelancers when the work is clearly explained.

### Item 1
- **Title:** Vue 3 Task Board - Components, State & localStorage
- **Description:** A small task manager built with Vue 3 Composition API. Includes a reusable child component with props and emits, computed filters (all / active / done), and persistence in localStorage. Responsive layout works on mobile.
- **Skills:** Vue.js 3, JavaScript, HTML5, CSS3, Frontend Development

### Item 2
- **Title:** Weather Cards - REST API Integration with Error Handling
- **Description:** Fetches live weather data from a free public API for four cities. Implements loading skeletons, per-request failure handling, a city filter, and an offline fallback so the UI never breaks. Responsive CSS grid.
- **Skills:** JavaScript, REST APIs, fetch, Responsive Design, Debugging

### Item 3
- **Title:** Responsive Bug Fix - Before & After Case Study
- **Description:** A before/after comparison of a real mobile overflow issue: nowrap headings, fixed-width media, and a wide table. Each fix is documented with the CSS used (minmax(0,1fr), max-width:100%, overflow-x:auto).
- **Skills:** CSS3, Responsive Design, Debugging, HTML5

### Item 4
- **Title:** Vue Admin Dashboard - CRUD + REST + AI Insight
- **Description:** A client-app style admin inbox built with Vue 3 on live REST data (JSONPlaceholder). Full CRUD: create, edit and delete messages through a validated modal form, with search, status/topic filters, and pagination. Includes an on-device "AI insight" panel (keyword extraction + lexical sentiment) that runs with zero network calls and is designed as a drop-in slot for a production LLM. Works offline with cached sample data.
- **Skills:** Vue.js 3, JavaScript, REST APIs, CRUD, HTML5, CSS3

### Item 5
- **Title:** Python CSV Report Automation Tool
- **Description:** A single-file Python CLI (standard library only, no pip installs) that turns a messy client orders export into a cleaned dataset and a human-readable report. Pipeline: dedupe (exact rows + repeated order ids, keep-first), validate (emails, amounts, dates), normalize (ISO/US/EU date formats, region spelling), aggregate (revenue by region/product/customer). Bad rows are written out with reasons instead of being silently dropped.
- **Skills:** Python, Automation, Data Cleaning, CLI, Data Quality

## 4. Portfolio thumbnails

Rendered cover images live next to the demos in this repo: `cover-admin-dashboard.png` and `cover-python-tool.png` (plus one per earlier demo). Use them as portfolio thumbnails.

## 5. What to do next

1. All five projects are live on GitHub Pages (links above).
2. The Freelancer portfolio now carries items 1–5.
3. Bid on small admin-dashboard / data-automation jobs and link the relevant demo.
