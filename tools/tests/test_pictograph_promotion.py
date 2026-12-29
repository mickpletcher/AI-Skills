"""Fail-closed tests of the checklist, not proof of any platform result."""
import copy,hashlib,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"tools"))
from check_pictograph_promotion import assess,GATES,TARGETS

class PictographPromotionTests(unittest.TestCase):
    def setUp(self):
        self.report={"version":"0.2.2","instruction_sha256":{k:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for k,p in TARGETS.items()},
                     "gates":{k:{"state":"passed","scope":v,"evidence":"Fictional checklist test only"} for k,v in GATES.items()}}
    def test_all_gates_required_and_hold(self):
        self.assertEqual(assess(self.report,ROOT)["decision"],"eligible_for_owner_review")
        for name in GATES:
            bad=copy.deepcopy(self.report);bad["gates"][name]["state"]="not_run"
            self.assertEqual(assess(bad,ROOT)["decision"],"HOLD")
            del bad["gates"][name]
            with self.assertRaises(ValueError):assess(bad,ROOT)
    def test_wrong_scope_and_stale_hash_rejected(self):
        bad=copy.deepcopy(self.report);bad["gates"]["claude_native_activation_and_delivery"]["scope"]="bounded"
        with self.assertRaises(ValueError):assess(bad,ROOT)
        bad=copy.deepcopy(self.report);bad["instruction_sha256"]["codex"]="0"*64
        with self.assertRaises(ValueError):assess(bad,ROOT)
        bad=copy.deepcopy(self.report);bad["version"]="0.2.1"
        with self.assertRaises(ValueError):assess(bad,ROOT)
