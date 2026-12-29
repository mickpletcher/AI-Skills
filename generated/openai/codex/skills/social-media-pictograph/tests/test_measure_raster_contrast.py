import importlib.util
from pathlib import Path
import tempfile
import json
import struct
import subprocess
import sys
import unittest
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("contrast",ROOT/"scripts/measure_raster_contrast.py")
contrast=importlib.util.module_from_spec(spec);spec.loader.exec_module(contrast)

class RasterContrastTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.file=Path(self.tmp.name)/"test.png"
        image=Image.new("RGB",(32,32),"white")
        image.putpixel((3,3),(0,0,0))
        image.putpixel((5,5),(126,126,126))
        image.putpixel((8,8),(170,170,170))
        image.save(self.file)
    def test_each_mark_minimum_no_average(self):
        samples=[{"label":"Strong","kind":"mark","foreground":[3,3],"background":[0,0]},
                 {"label":"Weak","kind":"mark","foreground":[8,8],"background":[0,0]}]
        result=contrast.measure(self.file,samples)
        self.assertEqual(result["samples"][0]["ratio"],21.0)
        self.assertFalse(result["samples"][1]["passed"])
        self.assertFalse(result["all_sample_pairs_pass"])
        self.assertLess(result["min_ratio_by_kind"]["mark"],3)
    def test_text_mark_independent_thresholds(self):
        sample={"label":"Sample","kind":"mark","foreground":[5,5],"background":[0,0]}
        self.assertTrue(contrast.measure(self.file,[sample])["all_sample_pairs_pass"])
        sample["kind"]="text"
        self.assertFalse(contrast.measure(self.file,[sample])["all_sample_pairs_pass"])
    def test_reject_bad_points_and_duplicate_label(self):
        sample={"label":"Sample","kind":"mark","foreground":[3,3],"background":[0,0]}
        for bad in ({**sample,"foreground":[32,32]},{**sample,"foreground":[0,0]},{**sample,"kind":"other"}):
            with self.assertRaises(ValueError):contrast.measure(self.file,[bad])
        with self.assertRaises(ValueError):contrast.measure(self.file,[sample,sample])
    def test_transparent_samples_fail_closed(self):
        im=Image.new("RGBA",(4,4),(255,255,255,0));im.save(self.file)
        with self.assertRaisesRegex(ValueError,"transparent"):
            contrast.measure(self.file,[{"label":"A","kind":"mark","foreground":[1,1],"background":[0,0]}])

    def test_16bit_grayscale_rejected_before_contrast_conversion(self):
        # 0 and 256 are both near black on a 0..65535 scale; Pillow's
        # direct RGBA conversion clips the second sample to white.
        Image.frombytes("I;16", (2, 1), struct.pack("<HH", 0, 256)).save(self.file)
        before = self.file.read_bytes()
        with Image.open(self.file) as im:
            self.assertEqual([im.getpixel((x, 0)) for x in range(2)], [0, 256])
        samples = [{"label": "Near black", "kind": "mark",
                    "foreground": [0, 0], "background": [1, 0]}]
        with self.assertRaisesRegex(ValueError, "Unsupported raster sample mode"):
            contrast.measure(self.file, samples)
        self.assertEqual(self.file.read_bytes(), before)

    def test_16bit_grayscale_cli_rejects_without_pass_report(self):
        Image.frombytes("I;16", (2, 1), struct.pack("<HH", 0, 256)).save(self.file)
        samples = self.file.with_suffix(".json")
        samples.write_text(json.dumps([{"label": "Near black", "kind": "text",
                                        "foreground": [0, 0], "background": [1, 0]}]),
                           encoding="utf-8")
        result = subprocess.run([sys.executable, str(ROOT/"scripts/measure_raster_contrast.py"),
                                 str(self.file), "--samples", str(samples)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("Unsupported raster sample mode", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_8bit_grayscale_preserves_samples_and_thresholds(self):
        im = Image.new("L", (3, 1))
        im.putdata([0, 1, 255])
        im.save(self.file)
        samples = [{"label": "Near black", "kind": "mark",
                    "foreground": [0, 0], "background": [1, 0]},
                   {"label": "Black and white", "kind": "text",
                    "foreground": [0, 0], "background": [2, 0]}]
        result = contrast.measure(self.file, samples)
        self.assertEqual(result["samples"][0]["background_rgb"], [1, 1, 1])
        self.assertEqual(result["samples"][0]["ratio"], 1.0061)
        self.assertFalse(result["samples"][0]["passed"])
        self.assertEqual(result["samples"][1]["ratio"], 21.0)
        self.assertTrue(result["samples"][1]["passed"])
        self.assertFalse(result["all_sample_pairs_pass"])
