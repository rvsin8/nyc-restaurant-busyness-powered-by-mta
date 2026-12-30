# NYC restaurant and subway accessibility

As a New York commuter and food enthusiast, I wanted to explore how restaurant locations relate to subway access and reported station traffic. The original notebook paired Google Maps data with an MTA ridership export and calculated a deterministic accessibility score. It did **not** observe actual restaurant crowds or waits.

## The transit-and-table ledger

The December 29 study independently checked every nearest-station assignment and six inclusion rules. The following original vector figures use only its frozen aggregate outputs. No crowd estimates, restaurant rankings or live observations are implied.

![Historical accessibility proxy, top ten station complexes with decimal proxy values and separate permit counts](images/turnstile-ledger-dec29.svg)

![Six inclusion rules retain 26,624 down to 17,839 permits, with 10 of 10 top station complexes in common; Flushing remains third though its permits and proxy fall](images/turnstile-sensitivity-dec29.svg)

[Read both figures as exact tables, reproduce the graphics, and inspect the previous chart](repro/FIGURES_DEC29.md).

## A reproducible public-data rebuild

The original two Kaggle snapshots could not be recovered. Rather than invent ratings or scrape commercial map data, this revision queries official [MTA monthly station ridership](https://data.ny.gov/Transportation/MTA-Subway-Station-Monthly-Ridership-Beginning-Feb/ak4z-sape) and [NYC restaurant inspection records](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j). An actual run linked 26,622 inspection permit records to 424 station complexes; 420 received matches. Times Sq–Port Authority led the summed proxy, followed by Grand Central and Flushing–Main St. Union Sq was eighth. That is not a recommendation of the best restaurants or shortest waits.

- [Dataset sources, commands and limitations](repro/DATA.md)
- [Verified aggregate run](repro/official-recovery-result.json)
- [Historical notebook](notebooks/analysis.ipynb) — now parameterized and refuses missing original data.
- [Archived Turnstile Test](https://github.com/rvsin8/nyc-restaurant-busyness-powered-by-mta/tree/ux/turnstile-test-dec21) — an earlier visual comparison, not a live crowd measure.

The original results pictured below are retained as historical illustrations, not the new run. Their data snapshots were not recovered.

<details><summary>Historical illustrations (original data unavailable)</summary>

![Archived accessibility heatmap](images/heat_map.png)
![Archived station comparison](images/top_subway_results.png)

</details>

The new analysis produces local permit-to-station and aggregated station CSVs from documented APIs. Raw source files and private or per-business artifacts are not bundled. There are no fabricated customer ratings, model labels or live waits.

### Snapshot integrity

A normal `fetch` creates a new snapshot directory only after both API responses
pass validation and their query URLs, retrieval timestamp and SHA-256 digests
are recorded. It refuses existing directories. `analyze` verifies the receipt
before reading and checks the bytes again after loading. For a manually
recovered source pair with no receipt, `--allow-unreceipted` permits analysis
and explicitly records `source_receipt_verified: false`; a present mismatched
receipt is never ignored. A receipt is an internal consistency check, not a
provider-signed proof of provenance.

Choose a new `--output-dir` each time. All three outputs appear together
only after successful writing. Run the offline regression suite:

```bash
python -m unittest repro.test_official -v
```

The synthetic end-to-end fixture checks nearest-station distance and score
against an independent same-longitude spherical calculation, duplicate
inspection handling, receipt verification and failed-write cleanup. It is not
new empirical restaurant or MTA data. The previously published aggregate
snapshot remains unchanged.

## December 29: independent geography and coverage audit

A separately fetched, receipt-verified official snapshot has 26,624 unambiguous
inspection permits and 424 station groups. The new brute-force spherical
geometry check compares every permit with every station, independently of
BallTree. All 26,624 assignments matched; maximum reported distance discrepancy
was about 1.3 × 10⁻⁹ m. No nearest-station ties were observed at a 10⁻⁵ m
tolerance.

The sensitivity study keeps the same nearest assignments and excludes distant
permits, stations with fewer than 60 reported month rows, or both. All six
scenarios kept the same top-ten station membership and the same first three
in this snapshot: Times Square, Grand Central and Flushing–Main Street. The
most restrictive scenario retains 17,839 permits. This checks the stability of
the **historical accessibility proxy**, not restaurant demand or live crowds.

See [the full sensitivity report](repro/SENSITIVITY_DEC29.md),
[aggregate results](repro/sensitivity-dec29.json), and
[the exact source receipt](repro/sensitivity-dec29-receipt.json).

## Definition sensitivity: what the ranking cannot establish

A second frozen study (same exact data and assignments, not new observations) tests eight predetermined scoring definitions. Four distance-offset variants retain the same top-ten membership, but at +1,000 m Grand Central and Flushing exchange places. Changing the definition matters more: Flushing is first by permit count, third by the original summed proxy, and 37th by mean permit score. A stable result under inclusion filters therefore does not imply a unique or validated ranking. [Read the frozen protocol, all findings and the aggregate rankings](repro/HEURISTIC_RESULTS_DEC29.md).
