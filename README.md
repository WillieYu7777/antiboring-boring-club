# Anti-Boring Adult Club — Infinite Curiosity Edition

An English, static website with eight idea decks, Right Now, local place recommendations, and a Madrid culture-event discovery deck. No separately purchased API key or backend is required; the online upgrade uses GitHub Models through Actions.

## Publish on GitHub Pages
1. Create a **public** GitHub repository (e.g. `anti-boring-madrid`) with default branch `main`.
2. Unzip this package. Upload the contents of `anti-boring-explorer/` to the repository root, including the hidden `.github/workflows/pages.yml` folder. On GitHub web, if hidden files are not uploaded, create `.github/workflows/pages.yml` manually and paste the supplied workflow file into it. Alternatively, use Git locally:
   ```sh
   git init -b main
   git add .
   git commit -m "Launch Madrid edition"
   git remote add origin https://github.com/YOUR-USERNAME/anti-boring-madrid.git
   git push -u origin main
   ```
3. In the repository, go to Settings → Pages → Build and deployment → Source → **GitHub Actions** (not Deploy from a branch).
4. Open Actions → Refresh Madrid events and publish Pages → Run workflow → main. Check both build and deploy jobs. GitHub Pages provides the website URL in Settings → Pages and the deploy job.
5. The workflow requests data twice per day (05:23 and 17:23 UTC), and also when manually run or pushed to main. GitHub scheduled workflows can be delayed and may be disabled after 60 days of repository inactivity; re-enable under Actions if needed.

## What updates
- The Madrid City Council cultural/leisure calendar (next 100 days) is downloaded and normalized to `data/events.json` in the deployment artifact and, in Vol. 05, the repository archive. The app filters the coming 30 days by default, and offers today, seven days and weekend options. Dates represent listed activity periods, not guaranteed daily sessions; always check the organizer.
- Spanish event names are kept as supplied; interface and mini challenges are in English. Mood classification is keyword-based, not an AI curator. Private venues or events absent from the city feed will not appear automatically; external cinema programme links supplement it.
- On a download failure the last committed event archive is preserved; initial deployment can fall back to the included December 2026 starter listings. Expired entries are filtered. The UI labels source mode, fetch date and stale status. No guarantee of same-day updates, availability or opening hours.
- `index.html` works offline using the bundled starter data and permanent ideas; online deployment reads the latest same-origin JSON on page load. Favorites stay in the current browser/origin. Existing local-file favorites may not transfer to the hosted site.

## Source and attribution
Ayuntamiento de Madrid, [Actividades culturales y de ocio municipal en los próximos 100 días](https://datos.madrid.es/dataset/206974-0-agenda-eventos-culturales-100), CC BY 4.0. Fields are normalized, dates filtered and categories inferred; no endorsement implied. Starter listings were checked against Madrid municipal announcements on 7 December 2026. Place cards are suggestions, not verified open-now claims.

## Local development
`python -m http.server 8000` from this directory, then visit `http://localhost:8000`. `python scripts/update_events.py` fetches the source and replaces the local event JSON atomically only on success. Python standard library only. `scripts/city.js` is the reference for the inline agenda JS in index.html (edit both if changing its logic).

## Dora the Explorer
40 curated travel cards (10 per region), grouped by Spain, Southern Europe excluding Spain, other Europe, and World outside Europe (Anatolian Türkiye included). Each has mood, suggested trip length, named sights, seasonal guidance, a small creative challenge, map and route links from Madrid, and a visitor information link (or clearly labelled search). The cards are bundled in index.html, and work offline; external links require internet. Cards are editorial inspiration, not a live travel feed. Prices, opening dates, safety advisories and transport availability are not automatically verified. Madrid events continue to refresh through the existing GitHub Actions workflow. Travel favorites share the existing localStorage key, preserving prior favorites on the same origin.

## Infinite Curiosity upgrade (Vol. 05)

**Existing repository:** replace `index.html`, `README.md`, and `.github/workflows/pages.yml`; create `scripts/update_ideas.py` and `data/ideas.json`. `scripts/ideas.js` is the reference source for the inline curiosity code in `index.html`; optional to upload but included in the full package. Keep existing `scripts/update_events.py`, `scripts/city.js`, and `data/events.json` (do not overwrite a newer events archive). Upload or edit the workflow last, after all required files are present. Do not upload everything into the root directory. To install using Git, copy these files into a clone, commit and push to main. In GitHub Pages settings keep Source = GitHub Actions. Run the existing workflow manually once.

The twice-daily workflow checks which decks are due. Target intervals: daily for Useless Knowledge, Impossible Questions, Intellectual Rebellion and Right Now; every two days for First-Time Experiences and Pointless Creations; weekly for Midnight Cinema, Unfamiliar Places, Beginner Again, and each Dora region. It requests up to one new idea per due deck (up to two Right Now cards). An unsuccessful or rejected response leaves the old archive intact; missed decks are retried on the next run. One model request per due run. No API secret needs to be pasted into the public repo: `models: read` grants the built-in Actions token access to GitHub Models, using the configured `openai/gpt-4.1-mini` model. Free usage is rate-limited; if paid inference has already been enabled on the account, check the billing budget. This package does not enable paid billing or add a payment method. Model availability and permissions can change. If access is blocked, the Actions step may fail without deleting existing ideas. Review the log and GitHub Models settings; do not enter a key in client-side HTML.

The archive is append-only. Every accepted card is committed to `data/ideas.json`, and successful municipal data updates are committed to `data/events.json`. The workflow needs `contents: write` for this, plus the existing Pages permissions; repository protection rules may block the bot push. Failed pushes fail the build rather than force-pushing over your work. Do not replace or reorder the live archive after installation, since original deck favourites use indices. A fresh browser reads the entire archive; cached data supports saved cards if a later fetch fails. Browser-specific favourites and hidden items remain local to the same origin; the site never sends them to the model. The AI sees only a public editorial prompt and recent public idea titles. Feedback hides a generated idea locally, rather than training or personalizing the server-side model. Rabbit Hole links are searches, not an automatically verified recommendation graph.

Named films, factual topics, local places and destinations need a matching English Wikipedia article; films and places also pass lightweight keyword checks. The model generates the activity prompt, not the source extract. Wikipedia excerpts are shortened and attributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). These automated checks are not editorial fact-checking, do not verify opening hours, travel safety, exact movie availability or location suitability; always verify official information. The original Madrid calendar remains the only live event source. No AI-generated event listings are published. Seed ideas are editorial examples; no claim that live inference has run before deployment.

Test locally: `python scripts/update_ideas.py --self-test` (offline validation only). Serve the root with `python -m http.server 8000`. The first real GitHub Actions run is required to verify permissions, inference, municipal data fetch and deployment end to end.
