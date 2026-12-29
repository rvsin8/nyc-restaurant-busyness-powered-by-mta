# December 29 accessibility sensitivity audit

This is a fresh official-source snapshot, not a replay of the missing original
Kaggle files or a replacement for the December 22 report. Retrieval completed
at 2026-12-29T10:52:45.636365+00:00; the MTA query response hash matches the
December 22 receipt, while the DOHMH response hash changed. Both exact hashes
and query URLs are recorded in [the receipt](sensitivity-dec29-receipt.json).

## Method and results

Keep the original nearest-station assignment and formula. Independently
compute spherical great-circle distances from three-dimensional unit vectors,
using atan2 of cross-product magnitude and dot product, for every matched
permit versus every station. This checks implementation correctness, not
geocoding accuracy. The distance tolerance is 0.00001 m. All 26,624 permits ×
424 candidates (11,288,576 pairwise distances) were checked; zero mismatched
assignments and zero near ties; maximum discrepancy 1.2991563380637672e-9 m.

Six fixed inclusion scenarios:

| Scenario | Permits retained | Top-ten overlap with all matched |
|---|---:|---:|
| All matched | 26,624 | 10 |
| Within 1 km | 22,975 | 10 |
| Within 2 km | 24,283 | 10 |
| Full 60 reported rows | 20,992 | 10 |
| Within 1 km and full rows | 17,839 | 10 |
| Within 2 km and full rows | 18,800 | 10 |

The three leading station groups remain IDs 611 (Times Sq–Port Authority),
610 (Grand Central) and 447 (Flushing–Main St) across all six scenarios.
Full rank scores and counts are in [sensitivity-dec29.json](sensitivity-dec29.json).
The 60-row check is not evidence of 60 *distinct* months. No missing-month
imputation, distance-based reassignment, pedestrian network, travel time,
same-day ridership, business demand, or restaurant recommendation is inferred.

## Reproduction

Tested on Python 3.12.16 with NumPy 2.3.5, pandas 2.2.3,
scikit-learn 1.8.0. Install the repository's pinned requirements.

```sh
python -m unittest repro.test_official repro.test_sensitivity -v
python -m repro.official_data fetch --data-dir data/official-NEW
python -m repro.sensitivity --data-dir data/official-NEW > /tmp/sensitivity-NEW.json
```

If the original response bytes and receipt are available, point the command
at that directory. A new fetch may differ; compare both hashes against the
archived receipt before claiming an exact replay. The raw snapshots and
permit-level records remain local and are deliberately excluded from Git.
Eighteen test cases passed. The new synthetic tests check an equidistant
station pair, deliberately wrong assignment/distance, subset counts against
an analytic same-longitude distance, and duplicate permit rejection. Two
runs on the same fresh bytes produced identical JSON.
