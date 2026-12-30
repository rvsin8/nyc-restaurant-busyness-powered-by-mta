# NYC restaurant and subway accessibility

A reproducible spatial analysis linking NYC restaurant inspection permits to MTA station ridership. I built it to explore how restaurants relate to transit access, not to predict crowds or wait times.

![Historical accessibility proxy: leading station complexes, with permit counts separated from the proxy](images/turnstile-ledger-dec29.svg)
![Six inclusion scenarios and their retained permit counts](images/turnstile-sensitivity-dec29.svg)

## What the evidence shows

The December 29 official-data snapshot contains 26,624 unambiguous inspection permits and 424 station groups. Independent spherical-distance calculations matched every nearest assignment. Six coverage and distance scenarios retained the same ten leading station complexes; changing the scoring definition, however, changes the ranking.

## Reproduce

```sh
python -m pip install -r requirements.txt
python -m unittest repro.test_official repro.test_sensitivity repro.test_heuristic_sensitivity repro.test_figures -v
python -m repro.official_data --help
```

[Source data, query receipts and commands](repro/DATA.md) · [Geography and sensitivity](repro/SENSITIVITY_DEC29.md) · [Scoring definitions](repro/HEURISTIC_RESULTS_DEC29.md) · [Figure reproduction](repro/FIGURES_DEC29.md).

The original historical Kaggle inputs were unavailable; the [parameterized notebook](notebooks/analysis.ipynb) refuses missing sources. The official-data rebuild uses [MTA monthly ridership](https://data.ny.gov/Transportation/MTA-Subway-Station-Monthly-Ridership-Beginning-Feb/ak4z-sape) and [NYC restaurant inspections](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j). The proxy is reported station entries divided by straight-line distance in metres plus 50. It is not measured restaurant demand, walking distance, customer ratings or live busyness.

[Full research record and historical illustrations](README-RESEARCH.md).
