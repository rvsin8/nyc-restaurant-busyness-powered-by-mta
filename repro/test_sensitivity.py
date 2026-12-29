import json
import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from .official_data import analyze, fetch, load
from .sensitivity import independent_nearest_station_audit, run, summarize_scenarios


class SensitivityTests(unittest.TestCase):
    def fixture(self, root):
        station = lambda id, lat, entries, months: {
            "station_complex_id": id, "station_complex": f"Station {id}",
            "latitude": lat, "longitude": -73.98, "total_ridership": entries,
            "month_rows": months,
        }
        permit = lambda id, lat: {
            "camis": id, "dba": "Synthetic fixture", "boro": "Manhattan",
            "latitude": lat, "longitude": -73.98,
            "latest_inspection": "2026-12-19T00:00:00.000",
        }
        fixtures = {
            "mta": [station("1", 40.70, 1000, 60), station("2", 40.80, 2000, 30)],
            "restaurants": [permit("10", 40.70), permit("11", 40.705),
                            permit("12", 40.715), permit("13", 40.80),
                            permit("14", 40.83), permit("15", 40.75)],
        }

        def download(args, **kwargs):
            path = Path(args[-1])
            path.write_text(json.dumps(fixtures[path.stem]))

        source = root / "snapshot"
        with patch("repro.official_data.subprocess.run", side_effect=download):
            fetch(source)
        return source

    def test_coverage_subsets_and_tie(self):
        with tempfile.TemporaryDirectory() as t:
            source = self.fixture(Path(t))
            actual = run(source)
            self.assertEqual(actual["independent_nearest_station_check"]["matched_permits_checked"], 6)
            self.assertEqual(actual["independent_nearest_station_check"]["permits_with_tied_nearest_station"], 1)
            rows = actual["scenarios"]
            self.assertEqual(rows["all_matched"]["permits_retained"], 6)
            self.assertEqual(rows["within_1000m"]["permits_retained"], 3)
            self.assertEqual(rows["within_2000m"]["permits_retained"], 4)
            self.assertEqual(rows["within_1000m_and_full_rows"]["permits_retained"], 2)
            self.assertEqual(rows["within_2000m_and_full_rows"]["permits_retained"], 3)
            self.assertEqual(rows["within_1000m_and_full_rows"]["top10"][0]["station_complex_id"], "1")
            expected = 1000/50 + 1000/(50+6371000*math.radians(.005))
            self.assertAlmostEqual(rows["within_1000m_and_full_rows"]["top10"][0]["total_proxy"], expected, places=9)
            for scenario in rows.values():
                self.assertEqual(scenario["permits_excluded"] + scenario["permits_retained"], 6)

    def test_false_assignment_and_distance_fail(self):
        with tempfile.TemporaryDirectory() as t:
            source = self.fixture(Path(t))
            _, matches, _ = analyze(source)
            stations, _, _ = load(source)
            row = matches.index[matches.camis == "10"][0]
            bad_station = matches.copy()
            bad_station.loc[row, "station_complex_id"] = "2"
            with self.assertRaisesRegex(ValueError, "not independently nearest"):
                independent_nearest_station_audit(stations, bad_station)
            bad_distance = matches.copy()
            bad_distance.loc[row, "distance_m"] += 1
            with self.assertRaisesRegex(ValueError, "does not match"):
                independent_nearest_station_audit(stations, bad_distance)

    def test_duplicate_permit_refused(self):
        with tempfile.TemporaryDirectory() as t:
            source = self.fixture(Path(t))
            _, matches, _ = analyze(source)
            matches.loc[matches.index[0], "camis"] = matches.camis.iloc[1]
            with self.assertRaisesRegex(ValueError, "one matched row"):
                summarize_scenarios(matches)


if __name__ == "__main__":
    unittest.main()
