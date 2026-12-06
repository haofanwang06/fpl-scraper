"""Daily FPL snapshot.

Fetches Fantasy Premier League's public bootstrap-static endpoint and writes:
  data/players.json  - latest snapshot of every player (names, teams, stats)
  data/history.csv   - one row per player per day (date,id,price,selected,form,points)

Run once a day by .github/workflows/scrape.yml. Re-running on the same day
replaces that day's rows rather than duplicating them.
"""
import csv
import datetime as dt
import json
import os
import sys
import time

import requests

URL = "https://fantasy.premierleague.com/api/bootstrap-static/"
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
HISTORY = os.path.join(DATA_DIR, "history.csv")
LATEST = os.path.join(DATA_DIR, "players.json")
FIELDS = ["date", "id", "price", "selected", "form", "points"]
POSITIONS = {1: "GKP", 2: "DEF", 3: "MID", 4: "FWD"}


def fetch(retries=3):
    headers = {"User-Agent": "Mozilla/5.0 (daily-scrape-dashboard; GitHub Actions)"}
    for attempt in range(1, retries + 1):
        try:
            r = requests.get(URL, headers=headers, timeout=30)
            r.raise_for_status()
            return r.json()
        except Exception as e:  # network blips, 5xx while FPL updates
            print(f"attempt {attempt} failed: {e}", file=sys.stderr)
            if attempt == retries:
                raise
            time.sleep(20 * attempt)


def build(raw, today):
    teams = {t["id"]: t["short_name"] for t in raw["teams"]}
    players, rows = [], []
    for p in raw["elements"]:
        price = p["now_cost"] / 10
        players.append({
            "id": p["id"],
            "name": p["web_name"],
            "full_name": f'{p["first_name"]} {p["second_name"]}',
            "team": teams.get(p["team"], "?"),
            "pos": POSITIONS.get(p["element_type"], "?"),
            "price": price,
            "selected": float(p["selected_by_percent"]),
            "form": float(p["form"]),
            "points": p["total_points"],
            "status": p["status"],
        })
        rows.append({"date": today, "id": p["id"], "price": price,
                     "selected": p["selected_by_percent"], "form": p["form"],
                     "points": p["total_points"]})
    return players, rows


def write(players, rows, today):
    os.makedirs(DATA_DIR, exist_ok=True)
    existing = []
    if os.path.exists(HISTORY):
        with open(HISTORY, newline="") as f:
            existing = [r for r in csv.DictReader(f) if r["date"] != today]
    with open(HISTORY, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(existing + rows)
    with open(LATEST, "w") as f:
        json.dump({"updated": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                   "date": today, "players": players}, f, separators=(",", ":"))


def main():
    today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    players, rows = build(fetch(), today)
    if not players:
        sys.exit("FPL returned no players; not overwriting data")
    write(players, rows, today)
    print(f"{today}: saved {len(players)} players")


if __name__ == "__main__":
    main()
