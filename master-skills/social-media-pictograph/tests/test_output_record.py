import copy
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("validator", ROOT/"scripts/validate_output_record.py")
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)

class RecordTests(unittest.TestCase):
    def setUp(self):
        self.sample = v.load_record(ROOT/"fixtures/output-record-design-only.json")

    def test_design_only_and_schema_fields(self):
        self.assertTrue(v.validate(self.sample)["record_valid"])
        schema=json.loads((ROOT/"references/output-record.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(set(schema["required"]), set(self.sample))
        self.assertEqual(set(schema["properties"]["operations"]["required"]), set(v.OPERATIONS))
        self.assertEqual(set(schema["properties"]["checks"]["required"]), set(v.CHECKS))

    def test_design_only_false_claims_rejected(self):
        for key,val in (("actual",[1080,1080]),("requested",[1080,1080])):
            bad=copy.deepcopy(self.sample);bad["dimensions"][key]=val
            with self.assertRaises(ValueError):v.validate(bad)
        for key in ("decode","mobile","text_contrast","alt_text_match"):
            bad=copy.deepcopy(self.sample);bad["checks"][key]=["passed","Fabricated"]
            with self.assertRaises(ValueError):v.validate(bad)
        for key,val in (("public_action",True),("alt_text",None),("brief",None),("privacy_gate","pending")):
            bad=copy.deepcopy(self.sample);bad[key]=val
            with self.assertRaises(ValueError):v.validate(bad)
        bad=copy.deepcopy(self.sample);del bad["operations"]["file_access"]
        with self.assertRaises(ValueError):v.validate(bad)

    def render_record(self, file):
        sample=copy.deepcopy(self.sample)
        sample.update(status="rendered-and-verified",artifact={"path":file.name,"format":"PNG","sha256":hashlib.sha256(file.read_bytes()).hexdigest(),"bytes":file.stat().st_size})
        sample["dimensions"]["actual"]=[40,40]
        sample["operations"]["artifact_delivery"]=["available","File exists and reopened"]
        sample["operations"]["raster_inspection"]=["available","Decoded"]
        sample["operations"]["code_execution"]=["available","Synthetic test created file"]
        for key in v.CHECKS:
            if key not in ("counts","exact_size","destination_overlay"):sample["checks"][key]=["passed","Synthetic fixture state only"]
        return sample

    def test_artifact_identity_and_false_verified_status(self):
        with tempfile.TemporaryDirectory() as folder:
            file=Path(folder)/"fixture.png";Image.new("RGB",(40,40),"white").save(file)
            record=self.render_record(file)
            self.assertEqual(v.validate(record,folder)["artifact_identity"],"passed")
            self.assertEqual(v.validate(record)["artifact_identity"],"not_run")
            for key in ("spelling","text_contrast","mobile","source_fidelity","privacy"):
                for state in ("not_run","not_applicable","failed"):
                    bad=copy.deepcopy(record);bad["checks"][key]=[state,"Not verified"]
                    with self.assertRaises(ValueError):v.validate(bad,folder)
            for key,val in (("sha256","0"*64),("bytes",1),("format","JPEG"),("path","../missing.png")):
                bad=copy.deepcopy(record);bad["artifact"][key]=val
                with self.assertRaises((OSError,ValueError)):v.validate(bad,folder)
            bad=copy.deepcopy(record);bad["dimensions"]["actual"]=[41,40]
            with self.assertRaises(ValueError):v.validate(bad,folder)
            bad=copy.deepcopy(record);bad["operations"]["artifact_delivery"]=["untested","No receipt"]
            with self.assertRaises(ValueError):v.validate(bad,folder)

    def test_strict_mismatch_is_draft(self):
        with tempfile.TemporaryDirectory() as folder:
            file=Path(folder)/"fixture.png";Image.new("RGB",(40,40),"white").save(file)
            record=self.render_record(file);record["dimensions"]["requested"]=[100,100]
            with self.assertRaises(ValueError):v.validate(record,folder)
            record["checks"]["exact_size"]=["failed","40x40 differs from 100x100"]
            with self.assertRaises(ValueError):v.validate(record,folder)
            record["status"]="rendered-draft"
            self.assertTrue(v.validate(record,folder)["record_valid"])

    def test_privacy_gate_and_named_route(self):
        blocked=copy.deepcopy(self.sample);blocked.update(status="needs-input",privacy_gate="pending",brief=None,alt_text=None,text_equivalent=None)
        blocked["checks"]["privacy"]=["not_run","Known sensitive fields"]
        self.assertTrue(v.validate(blocked)["record_valid"])
        for field in ("brief","alt_text","text_equivalent"):
            bad=copy.deepcopy(blocked);bad[field]="Synthetic private field"
            with self.assertRaises(ValueError):v.validate(bad)
        route=copy.deepcopy(blocked);route.update(status="routed-away",mode="none",route="github-social-preview",privacy_gate="not_required")
        self.assertTrue(v.validate(route)["record_valid"])
        route["route"]=None
        with self.assertRaises(ValueError):v.validate(route)

    def test_input_gate_examples_and_regressions(self):
        cases={name:v.load_record(ROOT/f"fixtures/output-record-{name}.json") for name in ("scale-stop","missing-source","privacy-stop")}
        for example in cases.values():
            self.assertTrue(v.validate(example)["record_valid"])
        for state in ("failed","passed","not_applicable"):
            bad=copy.deepcopy(cases["scale-stop"])
            bad["checks"]["counts"]=[state,"Not a final raster check"]
            with self.assertRaises(ValueError):v.validate(bad)
        for example in cases.values():
            for field in ("brief","alt_text","text_equivalent"):
                bad=copy.deepcopy(example);bad[field]="Do not produce design in a stop record"
                with self.assertRaises(ValueError):v.validate(bad)
        for gate in ("not_assessed","pending"):
            bad=copy.deepcopy(self.sample);bad["privacy_gate"]=gate
            with self.assertRaises(ValueError):v.validate(bad)
        bad=copy.deepcopy(cases["missing-source"]);bad["checks"]["privacy"]=["passed","Missing source cannot be cleared"]
        with self.assertRaises(ValueError):v.validate(bad)
        bad=copy.deepcopy(cases["scale-stop"]);bad["checks"]["spelling"]=["not_applicable","False waiver"]
        with self.assertRaises(ValueError):v.validate(bad)

    def test_duplicates_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            file=Path(folder)/"duplicate.json"
            file.write_text('{"status":"design-only","status":"rendered-and-verified"}',encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"Duplicate"):v.load_record(file)
