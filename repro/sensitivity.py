"""Audit nearest-station matching and coverage sensitivity of the historical proxy.

The same assignments are retained: scenarios exclude matched permits, never
reassign them or impute missing months. Results are not business demand data.
"""
import argparse
import json
from pathlib import Path

import numpy as np

from .official_data import analyze, load, source_hashes

EARTH_RADIUS_M = 6_371_000
DISTANCE_TOLERANCE_M = 1e-5


def independent_nearest_station_audit(stations, joined, *, chunk_size=128):
    """Brute-force spherical distances; do not use BallTree or its indices."""
    if chunk_size < 1:
        raise ValueError("chunk_size must be positive")

    def unit_vectors(lat, lon):
        phi, lam = np.radians(lat), np.radians(lon)
        return np.column_stack((np.cos(phi) * np.cos(lam),
                                np.cos(phi) * np.sin(lam), np.sin(phi)))

    station_xyz = unit_vectors(stations.latitude, stations.longitude)
    permit_xyz = unit_vectors(joined.latitude, joined.longitude)
    by_id = {ident: i for i, ident in enumerate(stations.station_complex_id)}
    chosen = np.array([by_id[ident] for ident in joined.station_complex_id])
    recorded_distances = joined.distance_m.to_numpy()
    num_ties = 0
    max_distance_error = 0.0
    for start in range(0, len(joined), chunk_size):
        stop = min(start + chunk_size, len(joined))
        v = permit_xyz[start:stop, None, :]
        w = station_xyz[None, :, :]
        # arctan2(norm(cross), dot) is stable even for identical locations.
        distances = EARTH_RADIUS_M * np.arctan2(np.linalg.norm(np.cross(v, w), axis=2),
                                                (v * w).sum(axis=2))
        minimum = distances.min(axis=1)
        chosen_distances = distances[np.arange(stop - start), chosen[start:stop]]
        if np.any(np.abs(chosen_distances - minimum) > DISTANCE_TOLERANCE_M):
            raise ValueError("assigned station is not independently nearest")
        error = np.max(np.abs(chosen_distances - recorded_distances[start:stop]))
        max_distance_error = max(max_distance_error, float(error))
        if error > DISTANCE_TOLERANCE_M:
            raise ValueError("reported station distance does not match independent geometry")
        near_ties = np.abs(distances - minimum[:, None]) <= DISTANCE_TOLERANCE_M
        num_ties += int(np.sum(near_ties.sum(axis=1) > 1))
    return {"matched_permits_checked": len(joined),
            "station_candidates_per_permit": len(stations),
            "tie_tolerance_m": DISTANCE_TOLERANCE_M,
            "permits_with_tied_nearest_station": num_ties,
            "max_absolute_distance_error_m": max_distance_error}


def summarize_scenarios(joined):
    if joined.empty or joined.camis.duplicated().any():
        raise ValueError("expected one matched row per permit")
    full = joined.month_rows == 60
    scenarios = (
        ("all_matched", np.ones(len(joined), dtype=bool)),
        ("within_1000m", joined.distance_m <= 1000),
        ("within_2000m", joined.distance_m <= 2000),
        ("full_60_reported_rows", full),
        ("within_1000m_and_full_rows", (joined.distance_m <= 1000) & full),
        ("within_2000m_and_full_rows", (joined.distance_m <= 2000) & full),
    )
    output = {}
    baseline_top = set()
    for name, mask in scenarios:
        subset = joined.loc[mask]
        ranking = (subset.groupby(["station_complex_id", "station_complex"], as_index=False)
                   .agg(permits=("camis", "count"), total_proxy=("accessibility_proxy", "sum"))
                   .sort_values(["total_proxy", "station_complex_id"], ascending=[False, True]))
        top = ranking.head(10).to_dict(orient="records")
        top_ids = {row["station_complex_id"] for row in top}
        if name == "all_matched":
            baseline_top = top_ids
        output[name] = {"permits_retained": len(subset),
                        "permits_excluded": len(joined) - len(subset),
                        "station_groups_retained": len(ranking),
                        "top10_overlap_with_all_matched": len(top_ids & baseline_top),
                        "top10": top}
    return output


def run(directory, *, require_receipt=True):
    summary, joined, _ = analyze(directory, require_receipt=require_receipt)
    stations, _, _ = load(directory)
    if source_hashes(directory) != summary["source_sha256"]:
        raise ValueError("source snapshot changed before independent check")
    checked = independent_nearest_station_audit(stations, joined)
    scenarios = summarize_scenarios(joined)
    if source_hashes(directory) != summary["source_sha256"]:
        raise ValueError("source snapshot changed during independent check")
    return {"source_sha256": summary["source_sha256"],
            "source_receipt_verified": summary["source_receipt_verified"],
            "provider_urls": summary["provider_urls"],
            "ridership_period": summary["ridership_period"],
            "quality": summary["quality"],
            "independent_nearest_station_check": checked,
            "scenarios": scenarios,
            "scope": ("Same nearest assignments, no imputation or reassignment. "
                      "60 reported rows are a coverage proxy, not a guarantee of 60 distinct months. "
                      "These are straight-line historical accessibility proxies, not observed visits, "
                      "walkability, restaurant demand or recommendations.")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--allow-unreceipted", action="store_true")
    args = parser.parse_args()
    result = run(args.data_dir, require_receipt=not args.allow_unreceipted)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
