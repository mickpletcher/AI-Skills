#!/usr/bin/env python3
"""Measure explicit foreground/background samples on an actual saved raster; not automatic visual certification."""
import argparse
import hashlib
import io
import json
from pathlib import Path
from PIL import Image, ImageOps

MAX_IMAGE = 32 * 1024 * 1024
MAX_PIXELS = 20_000_000
MAX_SAMPLES = 64
THRESHOLDS = {"text": 4.5, "mark": 3.0}


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate sample property: {key}")
        result[key] = value
    return result


def luminance(rgb):
    def linear(c):
        v = c / 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return sum(w * linear(c) for w, c in zip((0.2126, 0.7152, 0.0722), rgb))


def ratio(first, second):
    high, low = sorted((luminance(first), luminance(second)), reverse=True)
    return (high + .05) / (low + .05)


def measure(image_path, samples):
    if not isinstance(samples, list) or not 1 <= len(samples) <= MAX_SAMPLES:
        raise ValueError("Supply 1–64 visually selected sample pairs")
    with Path(image_path).open("rb") as f:
        data = f.read(MAX_IMAGE + 1)
    if len(data) > MAX_IMAGE:
        raise ValueError("Image exceeds byte limit")
    with Image.open(io.BytesIO(data)) as im:
        if im.format not in ("PNG", "JPEG") or getattr(im, "n_frames", 1) != 1 or im.width * im.height > MAX_PIXELS:
            raise ValueError("Only bounded single-frame PNG/JPEG supported")
        if im.info.get("icc_profile"):
            raise ValueError("Embedded ICC profile: use a separately authorized color-managed sRGB review copy")
        im.load()
        # Pillow clips integer grayscale samples to 8 bits on RGBA conversion.
        # Without a validated color/precision mapping, the result can falsely pass.
        if im.mode in ("I", "F") or im.mode.startswith("I;16"):
            raise ValueError(f"Unsupported raster sample mode {im.mode}: use a separately authorized 8-bit sRGB review copy")
        rgba = ImageOps.exif_transpose(im).convert("RGBA")
        samples_out = []
        seen = set()
        for pair in samples:
            if not isinstance(pair, dict) or set(pair) != {"label", "kind", "foreground", "background"}:
                raise ValueError("Sample needs label, kind, foreground and background")
            label, kind = pair["label"], pair["kind"]
            if not isinstance(label,str) or not label.strip() or len(label)>160 or label in seen or kind not in THRESHOLDS:
                raise ValueError("Invalid or duplicate sample label/kind")
            seen.add(label)
            points=[]
            for name in ("foreground","background"):
                pos = pair[name]
                if not isinstance(pos,list) or len(pos)!=2 or any(type(n) is not int for n in pos) or not (0<=pos[0]<rgba.width and 0<=pos[1]<rgba.height):
                    raise ValueError("Sample point outside actual display-oriented raster")
                points.append(tuple(pos))
            if points[0]==points[1]:
                raise ValueError("Foreground/background points must differ")
            colors=[rgba.getpixel(p) for p in points]
            if any(c[3]!=255 for c in colors):
                raise ValueError("Sample is transparent; actual composited background must be known")
            value=ratio(colors[0][:3], colors[1][:3])
            samples_out.append({**pair,"foreground_rgb":list(colors[0][:3]),"background_rgb":list(colors[1][:3]),
                                "ratio":round(value,4),"threshold":THRESHOLDS[kind],"passed":value>=THRESHOLDS[kind]})
    return {"image_sha256":hashlib.sha256(data).hexdigest(),"actual_dimensions":[rgba.width,rgba.height],
            "samples":samples_out, "all_sample_pairs_pass":all(x["passed"] for x in samples_out),
            "min_ratio_by_kind":{k:min(x["ratio"] for x in samples_out if x["kind"]==k) for k in THRESHOLDS if any(x["kind"]==k for x in samples_out)},
            "limitations":"Explicit sRGB opaque-pixel pairs only. Select interior strokes and immediate backgrounds for every meaningful mark and text/background combination, including worst regions; not exhaustive coverage, final semantic/visual review, destination preview or WCAG certification."}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("image",type=Path);p.add_argument("--samples",type=Path,required=True)
    args=p.parse_args()
    try:
        with args.samples.open("rb") as f:
            raw=f.read(32769)
        if len(raw)>32768: raise ValueError("Sample file exceeds size bound")
        result=measure(args.image,json.loads(raw.decode("utf-8"),object_pairs_hook=unique_pairs))
    except (ValueError,OSError,TypeError,KeyError) as exc:
        p.exit(2,f"Contrast measurement rejected: {exc}\n")
    print(json.dumps(result,indent=2,ensure_ascii=False))
    return 0 if result["all_sample_pairs_pass"] else 1


if __name__=="__main__":
    raise SystemExit(main())
