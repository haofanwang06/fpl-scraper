# FPL scraper: daily scrape → dashboard

- `scrape.py`: pulls Fantasy Premier League's public `bootstrap-static` API and saves `data/players.json` (latest) and `data/history.csv` (one row per player per day).
- `.github/workflows/scrape.yml`: runs the scraper on GitHub's servers every day at 06:23 UTC and commits the new data. Run it by hand from the **Actions** tab ("Run workflow").
- `index.html`: the dashboard, served by GitHub Pages. It shows the KPIs, the biggest price movers, a price-history chart and a sortable player table.

Your computer never needs to be on.

Live dashboard: https://haofanwang06.github.io/fpl-scraper/
