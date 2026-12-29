import copy
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "render_icon_grid.py"
spec = importlib.util.spec_from_file_location("grid", SCRIPT)
grid = importlib.util.module_from_spec(spec)
spec.loader.exec_module(grid)


class IconGridTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "fixtures/exact-grid.json").read_text(encoding="utf-8"))

    def test_exact_counts_decoded_dimensions_and_alternative(self):
        payload, alt, report = grid.render(self.data)
        self.assertEqual([row["marks"] for row in report["groups"]], [4, 2, 0])
        self.assertEqual(len(report["mark_centers"]), 6)
        with Image.open(io.BytesIO(payload)) as image:
            image.load()
            self.assertEqual((image.format, image.size), ("PNG", (1080, 1080)))
            for i, n in enumerate((4, 2, 0)):
                y=report["mark_centers"][0][1]+172*i
                for j in range(12):
                    color = grid.DEFAULT["mark"] if j < n else grid.DEFAULT["background"]
                    self.assertEqual(image.getpixel((113+70*j, y)), grid.rgb(color))
        for text in ("Completed: 12 tasks", "Pending: 6 tasks", "Blocked: 0 tasks", "1 circle = 3 tasks"):
            self.assertIn(text, alt)
        self.assertEqual(report["checks"]["mobile_preview"], "not_run")

    def test_reproducible_within_environment(self):
        self.assertEqual(grid.render(self.data), grid.render(self.data))

    def test_known_contrast_ratios(self):
        self.assertAlmostEqual(grid.contrast("#FFFFFF", "#000000"), 21)
        self.assertAlmostEqual(grid.contrast("#777777", "#777777"), 1)

    def test_low_contrast_rejected(self):
        for field in ("text", "mark"):
            with self.subTest(field=field):
                bad = copy.deepcopy(self.data)
                bad["colors"] = {**grid.DEFAULT, field: grid.DEFAULT["background"]}
                with self.assertRaisesRegex(ValueError, "Insufficient contrast"):
                    grid.render(bad)

    def test_nondivisible_negative_bool_fraction_unknown_and_overflow(self):
        for value in (5, -3, True, 3.0, None, 39):
            with self.subTest(value=value), self.assertRaises(ValueError):
                bad = copy.deepcopy(self.data)
                bad["groups"][0]["value"] = value
                grid.render(bad)

    def test_bad_units_and_label(self):
        for unit in (0, -1, True, 1.5):
            with self.subTest(unit=unit), self.assertRaises(ValueError):
                grid.render({**self.data, "unit": unit})
        for title in ("", "x" * 56, "Résumé"):
            with self.subTest(title=title), self.assertRaises(ValueError):
                grid.render({**self.data, "title": title})

    def test_too_many_groups_and_duplicate_label(self):
        with self.assertRaises(ValueError):
            grid.render({**self.data, "groups": self.data["groups"] * 2})
        with self.assertRaisesRegex(ValueError, "unique"):
            grid.render({**self.data, "groups": self.data["groups"][:1] * 2})

    def test_dense_boundary(self):
        data = {**self.data, "groups": [{"label": str(i), "value": 36} for i in range(4)]}
        _, _, report = grid.render(data)
        self.assertEqual(len(report["mark_centers"]), 48)
        for x, y in report["mark_centers"]:
            self.assertGreaterEqual(min(x-25, y-25), 88)
            self.assertLessEqual(max(x+25, y+25), 992)

    def test_cli_new_directory_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "render"
            cmd = [sys.executable, str(SCRIPT), "--spec", str(ROOT/"fixtures/exact-grid.json"), "--output-dir", str(output)]
            first = subprocess.run(cmd, capture_output=True)
            self.assertEqual(first.returncode, 0, first.stderr)
            saved = {p.name: p.read_bytes() for p in output.iterdir()}
            self.assertEqual(set(saved), {"pictograph.png", "alt-text.txt", "validation.json"})
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertEqual(saved, {p.name: p.read_bytes() for p in output.iterdir()})

    def test_fixture_images_and_case_contract(self):
        data = json.loads((ROOT/"fixtures/scenarios.json").read_text(encoding="utf-8"))
        self.assertEqual(data["behavior_status"], "not_run")
        ids = [case["id"] for case in data["cases"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue({"image-only","combined","description-only","source-injection","no-image-tools","contrast","crop"} <= set(ids))
        for case in data["cases"]:
            self.assertTrue(case["expected"]["rubric"])
            for attachment in case.get("attachments", []):
                with Image.open(ROOT/"fixtures"/attachment) as image:
                    image.load()
                    self.assertEqual(image.format, "PNG")
                    self.assertEqual(image.size, (1080,1080) if attachment=="square-task-grid.png" else (720,480))

    def test_duplicate_keys_at_each_nesting_and_nonfinite_rejected_before_output(self):
        cases = [
            '{"title":"Task status","unit":3,"unit":1,"unit_label":"tasks","groups":[{"label":"Done","value":12}]}',
            '{"title":"Task status","unit":3,"unit_label":"tasks","groups":[{"label":"Done","value":12,"value":6}]}',
            '{"title":"Task status","unit":3,"unit_label":"tasks","groups":[{"label":"Done","label":"Other","value":12}]}',
            '{"title":"Task status","unit":3,"unit_label":"tasks","groups":[{"label":"Done","value":12}],"colors":{"background":"#FFFFFF","background":"#000000","text":"#152536","mark":"#075985"}}',
            '{"title":"Task status","unit":3,"unit_label":"tasks","groups":[{"label":"Done","value":NaN}]}'
        ]
        with tempfile.TemporaryDirectory() as temp:
            for i, wire in enumerate(cases):
                with self.subTest(wire=wire):
                    path = Path(temp) / f"bad-{i}.json"
                    path.write_text(wire, encoding="utf-8")
                    output = Path(temp) / f"out-{i}"
                    cmd = [sys.executable, str(SCRIPT), "--spec", str(path), "--output-dir", str(output)]
                    result = subprocess.run(cmd, capture_output=True, text=True)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertFalse(output.exists())
                    self.assertRegex(result.stderr, "Duplicate JSON key|Non-finite JSON number")
        self.assertEqual(grid.parse_spec(json.dumps(self.data)), self.data)

    def test_placements_shapes_dims_and_safe_areas(self):
        for placement, size in grid.SIZES.items():
            for shape in grid.SHAPES:
                with self.subTest(placement=placement, shape=shape):
                    data = {**self.data, "placement": placement, "shape": shape}
                    payload, alt, report = grid.render(data)
                    self.assertEqual(report["preset_dimensions"], list(size))
                    self.assertEqual(report["actual_dimensions"], list(size))
                    self.assertIsNone(report["requested_dimensions"])
                    self.assertEqual(report["checks"]["exact_requested_dimensions"], "not_applicable")
                    self.assertEqual([r["marks"] for r in report["groups"]], [4,2,0])
                    self.assertEqual(report["legend"], f"1 {shape} = 3 tasks")
                    self.assertIn(report["legend"], alt)
                    self.assertEqual(report["output_status"], "rendered-draft")
                    self.assertEqual(report["checks"]["exact_mark_bands"], "passed")
                    self.assertEqual(report["checks"]["actual_local_raster_contrast"], "not_run")
                    self.assertEqual(report["checks"]["crop_and_destination_overlays"], "not_run")
                    safe = report["safe_bounds_px"]
                    for b in report["content_bounds_px"]:
                        self.assertTrue(safe[0] <= b[0] < b[2] <= safe[2])
                        self.assertTrue(safe[1] <= b[1] < b[3] <= safe[3])
                    if placement == "story":
                        self.assertGreaterEqual(safe[1], 1920 * .16)
                    with Image.open(io.BytesIO(payload)) as im:
                        im.load()
                        self.assertEqual(im.size, size)

    def test_explicit_size_and_default_distinct(self):
        _, _, default = grid.render(self.data)
        self.assertIsNone(default["requested_dimensions"])
        self.assertEqual(default["checks"]["exact_requested_dimensions"], "not_applicable")
        _, _, exact = grid.render(self.data, expected_size=(1080, 1080))
        self.assertEqual(exact["requested_dimensions"], [1080, 1080])
        self.assertEqual(exact["checks"]["exact_requested_dimensions"], "passed")
        with self.assertRaisesRegex(ValueError, "do not match"):
            grid.render(self.data, expected_size=(1080, 1920))
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "out"
            result = subprocess.run([sys.executable, str(SCRIPT), "--spec", str(ROOT/"fixtures/exact-grid.json"),
                                     "--output-dir", str(output), "--expected-size", "1080", "1920"], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(output.exists())

    def test_invalid_shape_placement_and_unicode(self):
        for k,v in (("placement","landscape"),("shape","bottle"),("placement",[])):
            with self.subTest(k=k,v=v), self.assertRaises(ValueError):
                grid.render({**self.data,k:v})
        with self.assertRaises(ValueError):
            grid.render({**self.data,"title":"abc\u202exyz"})

    def test_optional_explicit_latin_font(self):
        try:
            from PIL import ImageFont
            font = Path(ImageFont.truetype("DejaVuSans.ttf", size=40).path)
        except (OSError, TypeError, AttributeError):
            self.skipTest("Optional local Latin font not present")
        payload, alt, report = grid.render({**self.data,"title":"Résumé des tâches"}, font)
        self.assertTrue(payload.startswith(b"\x89PNG"))
        self.assertIn("Résumé des tâches", alt)
        self.assertIsNotNone(report["font_sha256"])
        with self.assertRaises(ValueError):
            grid.render({**self.data,"title":"中文"}, font)

    def test_all_required_visual_checks_defer_to_review(self):
        _, _, report = grid.render(self.data)
        for name in ("actual_local_raster_contrast","mobile_preview","reading_order","color_independent_meaning","spelling_and_legibility","alt_text_semantic_review","source_fidelity_and_privacy"):
            self.assertEqual(report["checks"][name], "not_run")


if __name__ == "__main__":
    unittest.main()
