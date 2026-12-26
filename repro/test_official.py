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
if __name__=="__main__":unittest.main()
