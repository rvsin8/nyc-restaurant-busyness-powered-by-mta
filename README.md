# NYC restaurant and subway accessibility

As a New York commuter and food enthusiast, I wanted to explore how restaurant locations relate to subway access and reported station traffic. The original notebook paired Google Maps data with an MTA ridership export and calculated a deterministic accessibility score. It did **not** observe actual restaurant crowds or waits.

## A reproducible public-data rebuild

The original two Kaggle snapshots could not be recovered. Rather than invent ratings or scrape commercial map data, this revision queries official [MTA monthly station ridership](https://data.ny.gov/Transportation/MTA-Subway-Station-Monthly-Ridership-Beginning-Feb/ak4z-sape) and [NYC restaurant inspection records](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j). An actual run linked 26,622 inspection permit records to 424 station complexes; 420 received matches. Times Sq–Port Authority led the summed proxy, followed by Grand Central and Flushing–Main St. Union Sq was eighth. That is not a recommendation of the best restaurants or shortest waits.

- [Dataset sources, commands and limitations](repro/DATA.md)
- [Verified aggregate run](repro/official-recovery-result.json)
- [Historical notebook](notebooks/analysis.ipynb) — now parameterized and refuses missing original data.
- [Archived Turnstile Test](https://github.com/rvsin8/nyc-restaurant-busyness-powered-by-mta/tree/ux/turnstile-test-dec21) — an earlier visual comparison, not a live crowd measure.

The original results pictured below are retained as historical illustrations, not the new run. Their data snapshots were not recovered.

![Archived accessibility heatmap](images/heat_map.png)
![Archived station comparison](images/top_subway_results.png)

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
