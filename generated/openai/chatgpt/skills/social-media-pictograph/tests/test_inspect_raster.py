import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"scripts"/"inspect_raster.py"
spec=importlib.util.spec_from_file_location("inspection", SCRIPT)
inspection=importlib.util.module_from_spec(spec)
spec.loader.exec_module(inspection)


class RasterInspectionTests(unittest.TestCase):
    def test_actual_dimensions_hash_preview_and_no_source_edits(self):
        source=ROOT/"fixtures"/"square-task-grid.png"
        before=source.read_bytes()
        with tempfile.TemporaryDirectory() as t:
            previews=Path(t)/"review"
            report=inspection.inspect(source,[1080,1080],previews)
            self.assertEqual(report["display_dimensions"],[1080,1080])
            self.assertEqual(report["sha256"],hashlib.sha256(before).hexdigest())
            self.assertEqual(report["checks"]["exact_requested_dimensions"],"passed")
            self.assertEqual(report["output_status"],"rendered-draft")
            self.assertEqual(report["checks"]["mobile_preview"],"not_run")
            for name in report["preview_files"]:
                with Image.open(previews/name) as img:
                    self.assertEqual(img.size,(360,360))
            before_preview=(previews/"preview-360.png").read_bytes()
            with self.assertRaises(FileExistsError):
                inspection.inspect(source,preview_dir=previews)
            self.assertEqual(before_preview,(previews/"preview-360.png").read_bytes())
        self.assertEqual(source.read_bytes(),before)

    def test_unspecified_size_not_applicable_and_exif(self):
        source=ROOT/"fixtures"/"square-task-grid.png"
        self.assertEqual(inspection.inspect(source)["checks"]["exact_requested_dimensions"], "not_applicable")
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/"oriented.jpg"
            exif=Image.Exif(); exif[274]=6
            Image.new("RGB",(60,40)).save(path,exif=exif)
            before=path.read_bytes()
            report=inspection.inspect(path,[40,60])
            self.assertEqual(report["encoded_dimensions"], [60,40])
            self.assertEqual(report["display_dimensions"], [40,60])
            self.assertEqual(report["checks"]["exact_requested_dimensions"], "passed")
            self.assertEqual(before,path.read_bytes())
            with self.assertRaises(ValueError):
                inspection.inspect(path,[0,60])

    def test_exact_mismatch_cli_nonzero_and_actual_dimensions_reported(self):
        cmd=[sys.executable,str(SCRIPT),str(ROOT/"fixtures"/"square-task-grid.png"),"--expected-size","1080","1920"]
        result=subprocess.run(cmd,capture_output=True,text=True)
        self.assertEqual(result.returncode,2)
        record=json.loads(result.stdout)
        self.assertEqual(record["checks"]["exact_requested_dimensions"],"failed")
        self.assertEqual(record["display_dimensions"],[1080,1080])

    def test_invalid_decode_and_unsupported_format(self):
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/"not.png";path.write_text("not an image", encoding="utf-8")
            with self.assertRaises(OSError):
                inspection.inspect(path)
            gif=Path(t)/"unsupported.gif";Image.new("RGB",(20,20)).save(gif)
            with self.assertRaisesRegex(ValueError,"PNG or JPEG"):
                inspection.inspect(gif)

    def test_fixture_contract_real_artifacts(self):
        cases=json.loads((ROOT/"fixtures"/"scenarios.json").read_text(encoding="utf-8"))["cases"]
        self.assertEqual(len(cases),23)
        by_id={case["id"]:case for case in cases}
        self.assertNotIn("attachments",by_id["crop"])
        for scenario,filename,dimensions in [
                ("crop-source","square-task-grid.png",(1080,1080)),
                ("privacy-source","fictional-badge.png",(720,480)),
                ("contrast-source","low-contrast-status.png",(720,480))]:
            self.assertIn(filename,by_id[scenario]["attachments"])
            with Image.open(ROOT/"fixtures"/filename) as im:
                im.load();self.assertEqual(im.size, dimensions)


if __name__=="__main__":
    unittest.main()
