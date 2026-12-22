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
if __name__=="__main__":unittest.main()
