import unittest
import pandas as pd
from .heuristic_sensitivity import rank_definitions


def fixture():
    rows = pd.DataFrame([
        {"camis":"a","station_complex_id":"10","station_complex":"A","total_ridership":100,"distance_m":0},
        {"camis":"b","station_complex_id":"20","station_complex":"B","total_ridership":300,"distance_m":500},
        {"camis":"c","station_complex_id":"20","station_complex":"B","total_ridership":300,"distance_m":500},
        {"camis":"d","station_complex_id":"3","station_complex":"C","total_ridership":100,"distance_m":0},
    ])
    rows["accessibility_proxy"] = rows.total_ridership / (rows.distance_m + 50)
    return rows


class HeuristicStudyTests(unittest.TestCase):
    def test_known_ranking_reversal_and_tie_policy(self):
        summary, rows = rank_definitions(fixture())
        self.assertEqual([r["station_complex_id"] for r in rows], ["10","3","20"])
        self.assertEqual(summary["baseline_50"]["top10"][0]["score"], 2)
        self.assertEqual(summary["offset_1000"]["top10"][0]["station_complex_id"], "20")
        self.assertEqual(summary["count_only"]["top10"][0]["score"], 2)
        self.assertEqual(summary["entries_only"]["top10"][0]["score"], 300)
        self.assertEqual(summary["baseline_50"]["spearman_resolved_ranks"], 1)
        self.assertEqual(len(summary),8)

    def test_inconsistent_station_and_duplicate_permit_rejected(self):
        rows = fixture()
        rows.loc[1,"total_ridership"] = 301
        with self.assertRaisesRegex(ValueError,"inconsistent station"):
            rank_definitions(rows)
        rows = fixture()
        rows.loc[1,"camis"] = "a"
        with self.assertRaisesRegex(ValueError,"unique matched"):
            rank_definitions(rows)

    def test_original_score_mismatch_rejected(self):
        rows = fixture()
        rows.loc[1,"accessibility_proxy"] = 1e6
        with self.assertRaisesRegex(ValueError,"independent factorization"):
            rank_definitions(rows)
