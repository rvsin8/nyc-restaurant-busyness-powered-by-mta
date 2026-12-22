# Source recovery: official public data, no made-up ratings

The archived notebook at `cfcd859a835e6616c5a18d7c197f6bda0285ee66` expects two files:
- `google_maps_restaurants(cleaned).csv`, Kaggle dataset ID **9421385**, version ID **14741942**.
- `MTA_Subway_Hourly_Ridership__2020-2024_20260205.csv`, Kaggle dataset ID **9421635**, version ID **14742263** (the notebook's directory label misleadingly says 2024-present).

The source code reads **Google Maps**, not Yelp as the former README said. These exact Kaggle source snapshots were not recovered from public or saved copies. The Google Maps source's redistribution and provenance are not established. We do not scrape Google Maps or create synthetic ratings/review counts/prices. The historical notebook now takes `NYC_RESTAURANTS_CSV` and `NYC_MTA_CSV` and stops if either is absent. It has no fresh metrics. Its old score was defined mathematically using two input features, so fitting a regressor to that same score is not independent restaurant-busyness validation.

## Rebuilt reproducible alternative

Two official public sources require no account, private token or scraping:
1. [MTA Subway Station Monthly Ridership: Beginning February 2017](https://data.ny.gov/Transportation/MTA-Subway-Station-Monthly-Ridership-Beginning-Feb/ak4z-sape). Aggregated reported entries for January 2020–December 2024, grouped by station complex ID, name and coordinates; also returned month-row count. These are station entries, not customer footfall at restaurants. Distinct complex IDs and coordinates verified; partial-month-report stations are flagged, not imputed.
2. [DOHMH New York City Restaurant Inspection Results](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j). Retrieve geographically valid public inspection records with inspection date at least 2023-01-01, grouped by permit ID (CAMIS), name, borough, zipcode, cuisine and coordinates and latest inspection. Deduplicate by CAMIS; exclude ambiguous ties at latest date. A permit inspection is **not evidence that a business is currently open**.

Both are available through documented public Open Data APIs. The exact SoQL URLs and geographic/time filters are in `official_data.py` and `official-recovery-result.json`. The original archives are not replaced: these are independent official data, not an exact historical notebook recreation, and they contain no Google/consumer ratings, price or actual waits. Source bytes are saved locally and excluded from Git. Provider terms should be checked before any commercial re-use or redistribution.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m repro.official_data fetch --data-dir data/official-2020-2024
python -m repro.official_data analyze --data-dir data/official-2020-2024 --output-dir outputs/official-2020-2024
python -m unittest repro.test_official -v
```

The fetch command writes the exact query, response hashes and retrieval time. A different snapshot may have different bytes, especially the continuously updated DOHMH dataset; do not claim identical results unless hashes match. Source failures, missing fields, invalid coordinates or truncated/limit-saturated API responses fail closed. Raw snapshots and per-business outputs are intentionally not included. The aggregate result JSON is public-source derived output from the verified run, not hardcoded app data.

## Actually run December 22, 2026

| Source/data audit | Result |
|---|---:|
| MTA unique station complex groups | 424 |
| Reported monthly rows | 24,673 |
| Groups with all 60 monthly rows | 276 |
| Reported entries, 2020–2024 | 4,641,556,887 |
| Unique geocoded DOHMH inspection permit records | 26,622 |
| Ambiguous latest permit rows excluded | 0 |
| Permits matched more than 2 km straight-line | 2,340 |
| Permits matched station with fewer than 60 month rows | 5,639 |

Nearest complex by Haversine distance, same deterministic score form as the earlier notebook:

`station's reported entries / (straight-line distance in meters + 50)`

Summed by nearest station, it prioritizes combinations of many nearby inspected permits and high reported station traffic. In this particular source/time-bounded run the rank order begins **Times Sq–Port Authority**, **Grand Central**, **Flushing–Main St**. **14 St–Union Sq ranks eighth**. This contradicts the older README's blanket assertion that Union Square is the best food stop; neither score measures actual customer demand, food quality, wait time, or walkability. Restaurant inspection dates span 2023–December 19, 2026, while ridership spans 2020–2024, so these are not time-matched observations. Cross-water proximity and missing station months make the score unsuitable for route guidance or restaurant recommendations.

See `official-recovery-result.json` for actual computed aggregates, source response SHA256s and the exact query. A second analysis on the same local bytes reproduced the summary, matched permit CSV and station summary byte-for-byte. Three input failure tests passed. Only derived aggregate JSON is bundled.
