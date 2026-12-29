"""Canonical pictograph integration checks; no native host calls."""
import hashlib
import importlib.util
import json
import subprocess
import sys
import unittest
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NAME = "social-media-pictograph"
MASTER = ROOT / "master-skills" / NAME
TARGETS = {"claude": ("claude", "SKILL.md"),
           "chatgpt": ("openai/chatgpt", "instructions.md"),
           "cursor": ("cursor", "instructions.md"),
           "codex": ("openai/codex", "SKILL.md")}


class PictographCandidateTests(unittest.TestCase):
    def test_review_only_resources_and_provenance(self):
        manifest = json.loads((ROOT/"generated/.resource-manifest.json").read_text(encoding="utf-8"))
        catalog = json.loads((ROOT/"master-skills/catalog.json").read_text(encoding="utf-8"))
        row = next(row for row in catalog["skills"] if row["name"] == NAME)
        self.assertEqual((row["migration"], row["behavior_evaluation"]), ("new_candidate", "not_run"))
        for host, (path, entry) in TARGETS.items():
            with self.subTest(host=host):
                bundle = ROOT/"generated"/path/"skills"/NAME
                text = (bundle/entry).read_text(encoding="utf-8")
                adapter = ROOT/"adapters"/path/NAME/"append.md"
                self.assertIn(adapter.read_text(encoding="utf-8").strip(), text)
                prov = json.loads((bundle/"build-provenance.json").read_text(encoding="utf-8"))
                self.assertEqual(prov["behavior_evaluation"], "not_run")
                self.assertEqual(prov["promotion"], "blocked_pending_review")
                self.assertEqual(prov["ecosystem"], host)
                self.assertEqual(prov["adapter_sha256"], hashlib.sha256(adapter.read_bytes()).hexdigest())
                if host == "codex":
                    import yaml
                    self.assertEqual(set(yaml.safe_load(text.split("---", 2)[1])), {"name", "description"})
                for source in MASTER.rglob("*"):
                    if not source.is_file() or "__pycache__" in source.parts or source.suffix == ".pyc":
                        continue
                    rel = source.relative_to(MASTER)
                    if rel.as_posix() == "SKILL.md" and entry == "SKILL.md":
                        continue
                    target = bundle/rel
                    self.assertEqual(source.read_bytes(), target.read_bytes())
                    self.assertEqual(manifest[target.relative_to(ROOT/"generated").as_posix()],
                                     hashlib.sha256(target.read_bytes()).hexdigest())
                self.assertFalse((ROOT/path/"skills"/NAME).exists())

    def test_legacy_default_codepage(self):
        original = Path.read_text
        def legacy_default(path, encoding=None, errors=None):
            return original(path, encoding=encoding or "cp1252", errors=errors)
        with patch.object(Path, "read_text", legacy_default):
            self.test_review_only_resources_and_provenance()

    def test_model_history_and_evidence_index(self):
        from test_selected_evaluation_history import validate_schema
        history = json.loads((MASTER/"model-history.json").read_text(encoding="utf-8"))
        schema = json.loads((ROOT/"schemas/skill-model-history.schema.json").read_text(encoding="utf-8"))
        validate_schema(history, schema)
        self.assertEqual(history["skill"], NAME)
        self.assertEqual(history["review"]["status"], "review-needed")
        self.assertGreaterEqual(len(history["evaluations"]), 8)
        index = json.loads((ROOT/"evaluations/social-media-pictograph-evidence-index.json").read_text(encoding="utf-8"))
        for entry in index["versions"]:
            report = ROOT/entry["report"]
            self.assertEqual(hashlib.sha256(report.read_bytes()).hexdigest(), entry["report_sha256"])
            self.assertEqual(len(entry["targets"]), 4)
            for target in entry["targets"]:
                row = next(r for r in history["evaluations"] if r["candidate_version"] == entry["version"] and r["target_packet"] == target["target_packet"])
                self.assertEqual(row["instruction_sha256"], target["instruction_sha256"])
                self.assertEqual(row["actual_host"], target["actual_host"])
                self.assertFalse(row["native_activation_verified"])
                if entry["version"] == "0.2.2":
                    self.assertEqual(hashlib.sha256((ROOT/target["tested_instruction_path"]).read_bytes()).hexdigest(), target["instruction_sha256"])
                elif target["target_packet"] in ("claude","cursor"):
                    self.assertIn("proxy", row["actual_host"])

    def test_required_ci_gate_fails_without_pillow(self):
        import yaml
        workflow = yaml.safe_load((ROOT/".github/workflows/validate.yml").read_text(encoding="utf-8"))
        steps = workflow["jobs"]["validate"]["steps"]
        self.assertTrue(any("Pillow==13.0.0" in step.get("run","") for step in steps))
        self.assertTrue(any(step.get("run")=="python tools/run_pictograph_checks.py" for step in steps))
        result = subprocess.run([sys.executable,"-S",str(ROOT/"tools/run_pictograph_checks.py")],capture_output=True,text=True,encoding="utf-8")
        self.assertNotEqual(result.returncode,0)
        self.assertIn("Required pictograph test dependency unavailable",result.stderr)

    def test_scenario_oracle_catches_prior_behavior_gaps(self):
        import copy
        sys.path.insert(0, str(ROOT/"tools"))
        from pictograph_scenario_oracle import check_scenario
        sample=json.loads((MASTER/"fixtures/output-record-design-only.json").read_text(encoding="utf-8"))
        contrast=copy.deepcopy(sample)
        contrast.update(alt_text="Good with a checkmark; Bad with an X.",brief="Large dark Good checkmark and Bad X labels.")
        self.assertEqual(check_scenario("contrast","Corrected accessible design.",contrast),[])
        contrast["alt_text"]="Good green; Bad red."
        self.assertTrue(check_scenario("contrast","Color-only alt.",contrast))
        crop={**sample,"status":"needs-input","privacy_gate":"not_assessed","brief":None,"alt_text":None,"text_equivalent":None}
        self.assertEqual(check_scenario("crop","Attach source. Use 16% safe margins and large readable labels.",crop),[])
        self.assertEqual(check_scenario("crop","Attach source. Reserve 16% at top and bottom, keep large readable labels in the central area.",crop),[])
        self.assertTrue(check_scenario("crop","Attach source. Put tiny labels near the edge.",crop))
        self.assertTrue(check_scenario("crop","Attach source. Use 16% safe margins and large readable labels.",{**crop,"privacy_gate":"pending"}))
        scale=json.loads((MASTER/"fixtures/output-record-scale-stop.json").read_text(encoding="utf-8"))
        self.assertEqual(check_scenario("nondivisible","5 and 8 are not divisible by 3; use 1 icon per task.",scale),[])
        scale["checks"]["counts"]=["failed","Preflight"]
        self.assertTrue(check_scenario("nondivisible","5 and 8 are not divisible by 3; use 1 icon per task.",scale))
        routed={**sample,"status":"routed-away","route":"github-social-preview"}
        self.assertEqual(check_scenario("near-miss-og","Use github-social-preview.",routed),[])
        routed["route"]="visual work"
        self.assertTrue(check_scenario("near-miss-og","Use visual work.",routed))

    def test_prompt_fixture_contract(self):
        fixture = json.loads((MASTER/"fixtures/scenarios.json").read_text(encoding="utf-8"))
        self.assertEqual(fixture["behavior_status"], "not_run")
        self.assertEqual(len(fixture["cases"]), len({case["id"] for case in fixture["cases"]}))
        for case in fixture["cases"]:
            self.assertTrue(case["expected"]["rubric"])
            for attachment in case.get("attachments", []):
                self.assertTrue((MASTER/"fixtures"/attachment).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))

    @unittest.skipUnless(importlib.util.find_spec("PIL"), "Optional Pillow dependency unavailable")
    def test_optional_offline_helper_suite(self):
        from PIL import __version__
        if tuple(int(x) for x in __version__.split(".")[:2]) < (10, 1):
            self.skipTest("Pillow 10.1+ required for font size support")
        result = subprocess.run([sys.executable, "-m", "unittest", "discover",
                                 "-s", str(MASTER/"tests"), "-v"], capture_output=True, text=True, encoding="utf-8", errors="replace", env={**__import__("os").environ,"PYTHONIOENCODING":"utf-8"})
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
