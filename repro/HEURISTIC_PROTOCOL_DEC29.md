# Frozen heuristic-identifiability audit

Question: does the station ranking from the historical accessibility score depend on arbitrary weighting choices, even when all 26,624 permit-to-station assignments remain fixed? This is a definition-sensitivity diagnostic, not a test of consumer demand, pedestrian accessibility, station capacity, or predictive accuracy.

Use the exact December 29 official snapshot and receipt, not a refetch. Required source SHA-256: `58b6adf01f241517f705024cbda92dccd46092cc0228dd43e5a7d5748ace7064` (MTA), `c88680a85e8b1019ae71ff92b45cc313d9a16b1a0474a6350bd8e5fb14bba0ee` (inspection records). Independently verify the source receipt before and after analysis, retain one row per unambiguous permit and all existing nearest assignments. No exclusions, reassignments, changed snapshot, imputed months, or outside data.

Define score for station \(s\), its assigned permit rows \(P_s\), reported 2020–24 entries \(R_s\), distance \(d_i\) in metres:

1. Baseline: \(R_s \sum_{i\in P_s}1/(d_i+50)\).
2. Offset sensitivity: replace 50 in the baseline with 10, 250, and 1,000, separately.
3. Count only: \(|P_s|\).
4. Reported entries only: \(R_s\), once per station (not multiplied by permit count).
5. Distance kernel only: \(\sum_{i\in P_s}1/(d_i+50)\).
6. Mean permit score: baseline divided by \(|P_s|\).

Use all assigned stations. Sort descending score, exact ties lexicographically by canonical string station ID (as in the existing pipeline). Report complete aggregate station rankings, top-ten and top-three membership overlap against baseline, each baseline top-three station's new rank, Spearman correlation using deterministic resolved ranks (not a hypothesis test), and score units. Report every scenario even if no ranking changes. Cross-check baseline top-ten IDs and numerical values against the earlier sensitivity report (absolute tolerance 1e-5). Confirm the baseline score can be reconstructed using the separately accumulated distance kernel and one station-specific entry count.

Publish only station-level aggregate values, hashes, method and caveats. Do not publish individual permit rows or infer present-day popularity, visits, walking access, waits, recommendations, or causal effects. No fitting, parameter selection, or optimization on these results. A rank shift is evidence of definition-dependence, not evidence that either definition is better.
