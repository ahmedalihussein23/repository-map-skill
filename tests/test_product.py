import importlib.util, tempfile, unittest
from pathlib import Path
SCRIPT=Path(__file__).resolve().parents[1]/"skills/repository-map/scripts/repo_map.py"
spec=importlib.util.spec_from_file_location("repo_map",SCRIPT); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
class Tests(unittest.TestCase):
 def test_inventory_is_bounded_and_skips_private(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d); (p/"a.py").write_text("secret source"); (p/"private").mkdir(); (p/"private/x").write_text("x")
   result=m.build_map(p,limit=1); self.assertFalse(result["content_read"]); self.assertNotIn("private/x",result["paths"]); self.assertEqual(result["file_count"],1)
