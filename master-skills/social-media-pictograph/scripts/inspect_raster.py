#!/usr/bin/env python3
"""Inspect a local PNG/JPEG and optionally create review-only previews; no source edits."""
import argparse
import hashlib
import io
import json
from pathlib import Path
from PIL import Image, ImageOps

MAX_BYTES = 32 * 1024 * 1024
MAX_PIXELS = 20_000_000


def inspect(path, expected_size=None, preview_dir=None):
    if expected_size is not None and (len(expected_size) != 2 or any(type(x) is not int or x <= 0 for x in expected_size)):
        raise ValueError("Expected dimensions must be two positive integers")
    with Path(path).open("rb") as f:
        data = f.read(MAX_BYTES+1)
    if len(data) > MAX_BYTES:
        raise ValueError("Raster is too large for bounded inspection")
    with Image.open(io.BytesIO(data)) as im:
        if im.format not in ("PNG", "JPEG") or getattr(im, "n_frames", 1) != 1:
            raise ValueError("Expected one PNG or JPEG image")
        if im.width*im.height > MAX_PIXELS:
            raise ValueError("Raster pixel budget exceeded")
        im.load()
        # Integer grayscale conversion clips rather than scales; never create
        # a misleading thumbnail. Metadata-only inspection needs no conversion.
        if preview_dir is not None and (im.mode in ("I", "F") or im.mode.startswith("I;16")):
            raise ValueError(f"Unsupported raster sample mode {im.mode}: use a separately authorized 8-bit sRGB review copy for previews")
        # EXIF orientation affects displayed width/height; do not rewrite source.
        display = ImageOps.exif_transpose(im)
        actual = list(display.size)
        match = None if expected_size is None else actual == list(expected_size)
        record = {"output_status": "rendered-draft", "format": im.format,
                  "encoded_dimensions": list(im.size), "display_dimensions": actual,
                  "expected_dimensions": expected_size, "byte_count": len(data),
                  "sha256": hashlib.sha256(data).hexdigest(),
                  "checks": {"decode_dimensions": "passed", "exact_requested_dimensions": "not_applicable" if match is None else "passed" if match else "failed",
                             "crop_and_destination_overlays": "not_run", "spelling_and_legibility": "not_run",
                             "actual_local_raster_contrast": "not_run", "color_independent_meaning": "not_run",
                             "mobile_preview": "not_run", "reading_order": "not_run",
                             "alt_text_semantic_review": "not_run", "source_fidelity_and_privacy": "not_run"},
                  "preview_files": [], "limitations": "Preview creation is not preview inspection. No visual, semantic, or platform compliance conclusion."}
        if preview_dir is not None:
            preview_dir = Path(preview_dir)
            # Alpha is composited on white for the review thumbnail only.
            rgba = display.convert("RGBA")
            base = Image.new("RGBA", rgba.size, "white")
            base.alpha_composite(rgba)
            view = base.convert("RGB")
            if view.width > 360:
                view.thumbnail((360, max(1, round(view.height*360/view.width))), Image.Resampling.LANCZOS)
            preview_dir.mkdir(exist_ok=False)
            view.save(preview_dir/"preview-360.png")
            ImageOps.grayscale(view).save(preview_dir/"preview-grayscale.png")
            record["preview_files"] = ["preview-360.png", "preview-grayscale.png"]
    return record


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("--expected-size", type=int, nargs=2)
    p.add_argument("--preview-dir", type=Path)
    a = p.parse_args()
    if a.expected_size and min(a.expected_size) <= 0:
        p.error("Expected dimensions must be positive")
    try:
        result = inspect(a.input, a.expected_size, a.preview_dir)
    except (ValueError, OSError, Image.DecompressionBombError) as exc:
        p.exit(1, f"Inspection failed: {exc}\n")
    print(json.dumps(result, indent=2))
    if result["checks"]["exact_requested_dimensions"] == "failed":
        p.exit(2, "Exact requested dimensions differ; do not claim verified delivery.\n")


if __name__ == "__main__":
    main()
