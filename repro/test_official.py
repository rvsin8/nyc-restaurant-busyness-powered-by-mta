import tempfile,unittest
from pathlib import Path
from .official_data import read_array,load
class TestSourceChecks(unittest.TestCase):
    def test_missing_source(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(FileNotFoundError):load(Path(t))
    def test_refuse_error_object(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"bad.json";p.write_text('{"error":"denied"}')
            with self.assertRaisesRegex(ValueError,"invalid"):read_array(p,500)
    def test_refuse_limit_saturation(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"truncated.json";p.write_text('[{},{}]')
            with self.assertRaisesRegex(ValueError,"truncated"):read_array(p,2)
    def test_duplicate_json_keys_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"bad.json";p.write_text('[{"camis":"1","camis":"2"}]')
            with self.assertRaisesRegex(ValueError,"duplicate JSON key"):read_array(p,500)
    def test_nonstandard_constants_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"bad.json";p.write_text('[{"latitude": NaN}]')
            with self.assertRaisesRegex(ValueError,"nonstandard JSON constant"):read_array(p,500)
    def test_per_row_not_just_union_of_columns(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"bad.json";p.write_text('[{"camis":"1"},{"dba":"x"}]')
            with self.assertRaisesRegex(ValueError,"row 2.*camis"):read_array(p,500,{"camis"})
    def test_null_required_field_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"bad.json";p.write_text('[{"camis":null}]')
            with self.assertRaisesRegex(ValueError,"row 1.*camis"):read_array(p,500,{"camis"})
    def test_exact_count_valid_and_invalid(self):
        from .official_data import exact_count
        self.assertEqual(exact_count("24673","month_rows"),24673)
        for value in ("1.2","NaN","Infinity",-1,True,None):
            with self.subTest(value=value),self.assertRaises(ValueError):exact_count(value,"count")
        with self.assertRaises(ValueError):exact_count("61","month_rows",60)
    def test_id_normalization(self):
        from .official_data import canonical_id
        self.assertEqual(canonical_id("00611","id"),canonical_id(611,"id"))
        for value in ("",None,True,"6.1"," 611",1.5,"abc"):
            with self.subTest(value=value),self.assertRaises(ValueError):canonical_id(value,"id")
    def test_inspection_window(self):
        from .official_data import inspection_timestamp
        self.assertEqual(inspection_timestamp("2023-01-01T00:00:00.000").year,2023)
        for value in ("2022-12-31","",None,"NaT","2023-01-01T00:00:00+00:00"):
            with self.subTest(value=value),self.assertRaises(ValueError):inspection_timestamp(value)
    def test_snapshot_receipt(self):
        from .official_data import URLS,source_hashes,verify_receipt
        import json
        with tempfile.TemporaryDirectory() as t:
            d=Path(t)
            for name in URLS:(d/(name+".json")).write_text("[{}]")
            with self.assertRaises(FileNotFoundError):verify_receipt(d)
            self.assertFalse(verify_receipt(d,required=False)[1])
            receipt={"urls":URLS,"sha256":source_hashes(d),"retrieved_utc":"2026-12-26T11:00:00+00:00"}
            (d/"source-receipt.json").write_text(json.dumps(receipt))
            self.assertTrue(verify_receipt(d)[1])
            (d/"mta.json").write_text("[{},{}]")
            with self.assertRaisesRegex(ValueError,"SHA-256 mismatch"):verify_receipt(d,required=False)
            receipt["sha256"]=source_hashes(d);receipt["urls"]={}
            (d/"source-receipt.json").write_text(json.dumps(receipt))
            with self.assertRaisesRegex(ValueError,"query mismatch"):verify_receipt(d)
    def test_failed_second_fetch_does_not_publish_partial_snapshot(self):
        from .official_data import fetch
        from unittest.mock import patch
        import subprocess
        with tempfile.TemporaryDirectory() as t:
            d=Path(t)/"snapshot"
            def download(args,**kwargs):
                if "restaurants.json" in args[-1]:raise subprocess.CalledProcessError(22,args)
                Path(args[-1]).write_text("[{}]")
            with patch("repro.official_data.subprocess.run",side_effect=download):
                with self.assertRaises(subprocess.CalledProcessError):fetch(d)
            self.assertFalse(d.exists())
            self.assertEqual(list(Path(t).iterdir()),[])
    def test_existing_snapshot_refused_before_network(self):
        from .official_data import fetch
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as t:
            with patch("repro.official_data.subprocess.run") as run:
                with self.assertRaises(FileExistsError):fetch(Path(t))
                run.assert_not_called()
if __name__=="__main__":unittest.main()
