1. One snapshot per week, taken on Wednesdays. Extra runs are kept but not used in change analysis — the change view uses one snapshot per ISO week.
2. Added a page cap so a malformed API response can't hang the extraction.
3. API resets from this network, GitHub API works, FSA recommends Open Data for regular pulls, so the extraction uses the Open Data XML files.
4. Both FSA hosts (api.ratings.food.gov.uk and ratings.food.gov.uk) are unreachable from your network. The GitHub API worked, so my network is fine in general — the FSA infrastructure specifically is not responding to me, likely because of Azure routing or geo-based throttling from my location.
5. ## Data source decision log
- **FSA API** (`api.ratings.food.gov.uk`): tested with `curl`, returned `Connection reset by peer` and TLS timeouts from this network. FSA applies traffic throttling to the API [citation:16].
- **FSA Open Data XML** (`ratings.food.gov.uk/api/open-data-files/FHRS{ID}en-GB.xml`): downloaded successfully via VPN (1.9 MB XML for City of London, FHRS508).
- **Decision:** use Open Data XML files for weekly snapshots. The FSA's own guidance recommends Open Data files for regular full local authority downloads [citation:2]. The extraction script downloads the XML, saves it raw, and the pipeline parses it in Silver.
- **Network note:** the FSA hosts are unreachable without VPN from this location. VPN is required for the extraction step.


## Data source decision log

- **API (VPN, 60s timeout):** `Operation timed out after 60006 milliseconds with 0 bytes received`
- **API (VPN, 120s timeout):** HTTP 429 — `"This is a CPU intensive query. Please either: try again later; limit results with a page size of 200 or less; use the open data xml download files (updated nightly)."`
- **XML (VPN):** `HTTP/2 200`, `content-length: 1960538` — full file downloaded successfully.
- **Decision:** use the Open Data XML files for weekly snapshots. The FSA API itself recommends this route for regular downloads, and the FSA's Best Practices page confirms Open Data is "the best option to get full daily updates." 
- **Network note:** FSA hosts require VPN from this location. The extraction script downloads the XML over VPN.

What to decide before writing Silver

You need to answer two questions, because they change the Silver schema:

Question 1: What does "stale" mean when RatingDate is NULL?
Options:

Exclude them from staleness ranking (they're "unknown", not "stale").
Include them as a separate "unknown age" category.
My read: exclude from the staleness ranking, but count them separately. A business with no rating date isn't stale — it's unknown. That's consistent with decision 6.

Question 2: What does "weakest performance" mean when Scores is empty but RatingValue is numeric?
Options:

Use RatingValue only (0–5), ignore scores entirely.
Use Scores where present, fall back to RatingValue where not.
Report both, and flag which businesses have missing scores.

