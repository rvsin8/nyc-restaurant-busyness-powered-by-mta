"""Check visible labels and values in the regenerated SVG evidence."""

import json
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

from repro.render_turnstile import ROOT, STATIONS, SCENARIOS, score_ledger, stress_ledger


class Figures(unittest.TestCase):
    def test_frozen_values_and_scope_are_visible(self):
        study = json.loads((ROOT / "repro/sensitivity-dec29.json").read_text())
        baseline = study["scenarios"]["all_matched"]["top10"]

        def visible(figure, path):
            figure.savefig(path, format="svg", metadata={"Date": None})
            root = ET.parse(path).getroot()
            return [t.text for t in root.iter("{http://www.w3.org/2000/svg}text")]

        with tempfile.TemporaryDirectory() as d:
            rank = visible(score_ledger(study), Path(d) / "rank.svg")
            sensitivity = visible(stress_ledger(study), Path(d) / "sensitivity.svg")
            for row in baseline:
                self.assertIn(STATIONS[row["station_complex_id"]], rank)
                self.assertIn(f'{row["total_proxy"]/1e6:.1f} M', rank)
                self.assertIn(f'{row["permits"]:,}', rank)
            for key, label in SCENARIOS:
                row = study["scenarios"][key]
                self.assertIn(label, sensitivity)
                self.assertIn(f'{row["permits_retained"]:,}', sensitivity)
            self.assertEqual(sensitivity.count("10/10"), 6)
            self.assertIn("NOT LIVE DEMAND OR RESTAURANT WAIT TIMES", rank)
            self.assertIn("COVERAGE IS A MODELING CHOICE", sensitivity)


if __name__ == "__main__":
    unittest.main()
