# Food Hygiene Trends

## About me
I'm Christabel Wamalwa, a data and emerging tech enthusiast passionate about reliable data infrastructure. I want to build a pipeline end-to-end, not just analyse data someone else has prepared. I chose food hygiene data because it's a real public dataset that changes over time — which makes it a good test of whether I can design a pipeline that tracks change honestly, rather than just loading a static file.


## What this project is

A pipeline that saves **weekly snapshots** of UK Food Standards Agency food hygiene ratings, 
cleans them, and answers:
**Are food hygiene ratings actually improving over time — and for which business types?**
Supporting questions it also answers:
Which business types currently have the weakest hygiene performance?
Which records are the stalest?

## The problem it solves

A single snapshot only tells you what a business scored today. It does not show whether things are getting better or worse. By saving a copy of the data every week, this pipeline builds the history needed to measure change. The raw snapshots are kept untouched so the analysis can be re-run or extended without calling the API again.

## Who it's for

Local authority food safety teams who need to see both current hygiene performance and whether ratings are improving over time for different business types.

## How it works

**Bronze** — every weekly raw JSON pull is saved with a timestamped filename in `data/raw/`. Untouched, committed to the repo.

**Silver** — cleaned and typed. One row per business **per snapshot**. Cleaning decisions applied here (see below).

**Gold** — two tables:
- `current_state` — one row per business, latest snapshot only. Answers: weakest business types, stalest records.
- `change` — two most recent snapshots per business, compared. Answers: improved / worsened / unchanged / disappeared. *(In progress — see "What's next".)*

**Data source** - FSA Open Data XML files, grouped by local authority. The FSA recommends Open Data files for regular full downloads , which matches this project's weekly snapshot pattern. The extraction script downloads the XML file for the chosen authority and saves it raw to data/raw/. The FSA API was tested but the endpoint was unreliable from this network; the XML host works via VPN.
FSA API returned a 429 throttle message recommending Open Data XML, and I  followed that recommendation.

**Serving** — a small Streamlit app reading the Gold tables.

## Key cleaning decisions

1. **Scotland is kept separate.** FHRS (England/Wales/NI) uses 0–5; FHIS (Scotland) uses "Pass"/"Improvement Required". They are never mixed in averages or trends.
2. **Unrated records are not used for performance.** "Exempt" and "Awaiting Inspection" are kept in the data but excluded from hygiene performance calculations — they never had a real score.
3. **The API gives the latest rating, not full history.** We are open about this: the change view is built from *our own* weekly snapshots, not a complete historical audit trail.
4. **Business types are grouped** into clearer categories (restaurants, takeaways, pubs, schools, etc.) so comparisons are meaningful.
5. **Sample sizes are always shown.** When a business type looks weaker, the number of businesses in that group is shown alongside it, so small groups don't distort conclusions.
6. **Stale = last inspection more than 24 months ago.** Missing dates are treated as "unknown", never as zero or a fake date.
7. **Deduplication uses the official FHRSID**, not names. The latest snapshot wins for current-state.
8. **Disappeared businesses are labelled "disappeared"**, not "closed" — we don't know why they left the data.

## How to run it

```bash
git clone https://github.com/Bellamalwa/food-hygiene-trends.git
cd food-hygiene-trends
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# fetch a snapshot (needs network)
python extract/fetch_establishments.py

# build the database from committed raw files (no network)
python sql/run_models.py

# run tests
python -m pytest tests/
```

## Project structure

food-hygiene-trends/
├── extract/
│ └── fetch_establishments.py # pulls weekly FHRS snapshot → data/raw/
├── data/
│ └── raw/ # committed weekly JSON snapshots (Bronze)
├── sql/
│ ├── 01_bronze.sql # load raw JSON into DuckDB
│ ├── 02_silver.sql # clean, type, flag (Silver)
│ ├── 03_gold_current.sql # current-state table (Gold)
│ ├── 04_gold_change.sql # change table (Gold, in progress)
│ └── run_models.py # runs the SQL in order
├── app/
│ └── app.py # Streamlit app
├── tests/
│ └── test_pipeline.py
├── README.md
├── requirements.txt
└── .gitignore


## What I'd explore next

- Change view (already accumulating snapshots)
- Risk-band-aware staleness using `BusinessTypeID`
- Scheduling automation (cron or GitHub Actions)
- Incremental loads instead of full rebuild
- Docker for reproducibility 