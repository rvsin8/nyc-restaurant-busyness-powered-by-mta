"""Replay frozen scoring definitions on the same receipt-verified assignments."""
import argparse
import csv
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from .official_data import analyze, source_hashes

PIN = {
    "mta": "58b6adf01f241517f705024cbda92dccd46092cc0228dd43e5a7d5748ace7064",
    "restaurants": "c88680a85e8b1019ae71ff92b45cc313d9a16b1a0474a6350bd8e5fb14bba0ee",
}
UNITS = {
    "baseline_50": "reported entries / metre summed over permits",
    "offset_10": "reported entries / metre summed over permits",
    "offset_250": "reported entries / metre summed over permits",
    "offset_1000": "reported entries / metre summed over permits",
    "count_only": "assigned permits",
    "entries_only": "reported station entries",
    "distance_only": "inverse metres summed over permits",
    "mean_permit_score": "reported entries / metre per permit",
}
OFFSETS = (10, 50, 250, 1000)


def rank_definitions(joined):
    if joined.empty or joined.camis.duplicated().any():
        raise ValueError("expected nonempty unique matched permits")
    scores, names = {}, {}
    for ident, rows in joined.groupby("station_complex_id"):
        ident = str(ident)
        if rows.total_ridership.nunique() != 1 or rows.station_complex.nunique() != 1:
            raise ValueError("inconsistent station metadata across assigned permits")
        distances = [float(d) for d in rows.distance_m]
        if not all(math.isfinite(d) and d >= 0 for d in distances):
            raise ValueError("invalid distance")
        names[ident] = rows.station_complex.iloc[0]
        entries = int(rows.total_ridership.iloc[0])
        kernel = {offset: math.fsum(1 / (d + offset) for d in distances) for offset in OFFSETS}
        baseline = entries * kernel[50]
        if not math.isclose(baseline, math.fsum(rows.accessibility_proxy), rel_tol=1e-12, abs_tol=1e-5):
            raise ValueError("original score differs from independent factorization")
        scores[ident] = {
            "baseline_50": baseline,
            "offset_10": entries * kernel[10],
            "offset_250": entries * kernel[250],
            "offset_1000": entries * kernel[1000],
            "count_only": len(rows),
            "entries_only": entries,
            "distance_only": kernel[50],
            "mean_permit_score": baseline / len(rows),
        }
    ranking = {}
    for scenario in UNITS:
        ranking[scenario] = sorted(scores, key=lambda i: (-scores[i][scenario], i))
    baseline = ranking["baseline_50"]
    baseline_rank = {i: j for j, i in enumerate(baseline, 1)}
    n = len(baseline)
    summary = {}
    rows = [{"station_complex_id": i, "station_complex": names[i]} for i in baseline]
    for scenario, order in ranking.items():
        ranks = {i: j for j, i in enumerate(order, 1)}
        for record in rows:
            ident = record["station_complex_id"]
            record[scenario + "_rank"] = ranks[ident]
            record[scenario + "_score"] = scores[ident][scenario]
        summary[scenario] = {
            "unit": UNITS[scenario],
            "top10_overlap": len(set(baseline[:10]) & set(order[:10])),
            "top3_overlap": len(set(baseline[:3]) & set(order[:3])),
            "baseline_top3_new_ranks": {i: ranks[i] for i in baseline[:3]},
            "spearman_resolved_ranks": (1 - 6 * sum((ranks[i] - baseline_rank[i]) ** 2 for i in order) / (n * (n*n - 1))) if n > 1 else None,
            "top10": [{"rank": ranks[i], "station_complex_id": i, "station_complex": names[i], "score": scores[i][scenario]} for i in order[:10]],
        }
    return summary, rows


def run(directory, archive):
    if source_hashes(directory) != PIN:
        raise ValueError("definition-sensitivity study requires exact frozen bytes")
    source, joined, _ = analyze(directory, require_receipt=True)
    summary, rows = rank_definitions(joined)
    old = json.loads(Path(archive).read_text())
    if old["source_sha256"] != PIN:
        raise ValueError("baseline archive does not describe the frozen snapshot")
    expected = old["scenarios"]["all_matched"]["top10"]
    actual = summary["baseline_50"]["top10"]
    if len(expected) != len(actual) or any(str(a["station_complex_id"]) != str(e["station_complex_id"])
        or not math.isclose(a["score"], e["total_proxy"], rel_tol=0, abs_tol=1e-5)
        for a, e in zip(actual, expected, strict=True)):
        raise ValueError("baseline archive mismatch")
    if source_hashes(directory) != PIN or not source["source_receipt_verified"]:
        raise ValueError("source changed during audit")
    return {
        "source_sha256": PIN,
        "source_receipt_verified": True,
        "baseline_top10_reproduced": True,
        "matched_permits": len(joined),
        "assigned_station_groups": len(rows),
        "scenarios": summary,
        "scope": "Definition sensitivity only: no observations of demand, crowds, walking access, wait times, business quality, or causal outcomes. No parameter fitting.",
    }, rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir", type=Path, required=True)
    p.add_argument("--baseline-archive", type=Path, default=Path("repro/sensitivity-dec29.json"))
    p.add_argument("--output-dir", type=Path, required=True)
    a = p.parse_args()
    result, rows = run(a.data_dir, a.baseline_archive)
    d = a.output_dir
    if d.exists() or d.is_symlink():
        raise FileExistsError(f"Refusing to overwrite {d}")
    d.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".heuristic-", dir=d.parent) as temp:
        output = Path(temp) / "results"
        output.mkdir()
        (output / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
        with (output / "rankings.csv").open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        output.rename(d)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
