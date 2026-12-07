# Anti-Boring Adult Club — Explorer Edition

An English, static website with eight idea decks, Right Now, local place recommendations, and a Madrid culture-event discovery deck. No API key or backend is required.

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
- The Madrid City Council cultural/leisure calendar (next 100 days) is downloaded and normalized to `data/events.json` in the deployment artifact, not committed to the repo. The app filters the coming 30 days by default, and offers today, seven days and weekend options. Dates represent listed activity periods, not guaranteed daily sessions; always check the organizer.
- Spanish event names are kept as supplied; interface and mini challenges are in English. Mood classification is keyword-based, not an AI curator. Private venues or events absent from the city feed will not appear automatically; external cinema programme links supplement it.
- On a scheduled download failure the previous deployment is preserved. Initial/manual deployment can fall back to the included December 2026 starter listings; expired entries are filtered. The UI labels source mode, fetch date and stale status. No guarantee of same-day updates, availability or opening hours.
- `index.html` works offline using the bundled starter data and permanent ideas; online deployment reads the latest same-origin JSON on page load. Favorites stay in the current browser/origin. Existing local-file favorites may not transfer to the hosted site.

## Source and attribution
Ayuntamiento de Madrid, [Actividades culturales y de ocio municipal en los próximos 100 días](https://datos.madrid.es/dataset/206974-0-agenda-eventos-culturales-100), CC BY 4.0. Fields are normalized, dates filtered and categories inferred; no endorsement implied. Starter listings were checked against Madrid municipal announcements on 7 December 2026. Place cards are suggestions, not verified open-now claims.

## Local development
`python -m http.server 8000` from this directory, then visit `http://localhost:8000`. `python scripts/update_events.py` fetches the source and replaces the local event JSON atomically only on success. Python standard library only. `scripts/city.js` is the reference for the inline agenda JS in index.html (edit both if changing its logic).

## Dora the Explorer
40 curated travel cards (10 per region), grouped by Spain, Southern Europe excluding Spain, other Europe, and World outside Europe (Anatolian Türkiye included). Each has mood, suggested trip length, named sights, seasonal guidance, a small creative challenge, map and route links from Madrid, and a visitor information link (or clearly labelled search). The cards are bundled in index.html, and work offline; external links require internet. Cards are editorial inspiration, not a live travel feed. Prices, opening dates, safety advisories and transport availability are not automatically verified. Madrid events continue to refresh through the existing GitHub Actions workflow. Travel favorites share the existing localStorage key, preserving prior favorites on the same origin.
