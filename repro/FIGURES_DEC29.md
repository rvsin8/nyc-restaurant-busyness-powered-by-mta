# Transit & Table — visual evidence

The current visuals are original editorial figures generated from [the frozen, receipt-verified aggregate sensitivity study](sensitivity-dec29.json). The old [station chart](../images/top_subway_results.png) is an archived illustration of earlier unavailable inputs and labels an unvalidated score as demand; it is not a comparison on the new snapshot. We retain it as history, not as the primary evidence.

## Figure 1: historical accessibility proxy, all matched

| Rank | Official station complex label | Proxy (millions, displayed rounded) | Permits |
| ---: | --- | ---: | ---: |
| 1 | Times Sq-42 St/Port Authority Bus Terminal (1,2,3,7,A,C,E,N,Q,R,W,S) | 170.4 M | 281 |
| 2 | Grand Central-42 St (4,5,6,7,S) | 143.6 M | 327 |
| 3 | Flushing-Main St (7) | 113.1 M | 1,111 |
| 4 | 34 St-Herald Sq (B,D,F,M,N,Q,R,W) | 80.1 M | 233 |
| 5 | 34 St-Penn Station (1,2,3) | 59.6 M | 148 |
| 6 | 34 St-Penn Station (A,C,E) | 55.8 M | 206 |
| 7 | Lexington Av/51-53 Sts (6,E,F) | 54.2 M | 314 |
| 8 | 14 St-Union Sq (4,5,6,L,N,Q,R,W) | 49.9 M | 151 |
| 9 | Fulton St (2,3,4,5,A,C,J,Z) | 48.6 M | 122 |
| 10 | 42 St-Bryant Pk/5 Av (7,B,D,F,M) | 43.8 M | 233 |

The proxy is station entries / (straight-line metres + 50), summed by nearest station complex. It is not ridership itself, restaurant demand, wait time, accessibility for people with disabilities, or an observed count of customers.

## Figure 2: sensitivity to six fixed filters

| Rule | Permits retained | Common top-ten |
| --- | ---: | ---: |
| all matched | 26,624 | 10/10 |
| within 1000m | 22,975 | 10/10 |
| within 2000m | 24,283 | 10/10 |
| full 60 reported rows | 20,992 | 10/10 |
| within 1000m and full rows | 17,839 | 10/10 |
| within 2000m and full rows | 18,800 | 10/10 |

Flushing–Main St retained rank 3 but the strictest filter reduced assigned permits from 1,111 to 481 and summed proxy from 113.1 to 98.6 million units. Coverage and rank are not the same claim.

## Re-render and validate

```sh
python -m pip install -r repro/requirements-figures.txt
python repro/render_turnstile.py --png
python -m unittest repro.test_figures
git diff --exit-code -- images/turnstile-ledger-dec29.svg images/turnstile-sensitivity-dec29.svg
```

Both figures were inspected as actual 1560-pixel-wide PNG renders. SVG text is preserved as text and all precise source values remain in JSON and these accessible tables. Two repeated SVG generations were byte-identical with Matplotlib 3.10.8. No external illustration, logo, map geometry, or raw permit records are introduced. This is a report visualization, not a new web app, model, or empirical experiment.
