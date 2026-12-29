#!/usr/bin/env python3
"""Offline bounded exact-count PNG renderer; no photo editing or network calls."""
import argparse
import hashlib
import io
import json
import math
import re
import unicodedata
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

SIZES = {"square": (1080, 1080), "portrait": (1080, 1350), "story": (1080, 1920)}
SHAPES = ("circle", "square", "diamond")
DEFAULT = {"background": "#F8FAFC", "text": "#152536", "mark": "#075985"}


def unique_object(pairs):
    value = {}
    for k, v in pairs:
        if k in value:
            raise ValueError(f"Duplicate JSON key: {k!r}")
        value[k] = v
    return value


def reject_constant(value):
    raise ValueError(f"Non-finite JSON number: {value}")


def parse_spec(text):
    return json.loads(text, object_pairs_hook=unique_object, parse_constant=reject_constant)


def rgb(value):
    if not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise ValueError("Colors must be #RRGGBB")
    return tuple(int(value[i:i+2], 16) for i in (1, 3, 5))


def luminance(value):
    channels = [x / 255 for x in rgb(value)]
    linear = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in channels]
    return sum(x * w for x, w in zip(linear, (0.2126, 0.7152, 0.0722)))


def contrast(a, b):
    light, dark = sorted((luminance(a), luminance(b)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def label(value, limit, font_path=None):
    # Preserve exact user spelling. Deliberately bound scripts to avoid treating
    # unshaped, missing or bidirectional glyphs as verified output.
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError(f"Expected nonempty text, at most {limit} characters")
    if value != unicodedata.normalize("NFC", value):
        raise ValueError("Use NFC-normalized labels; do not silently change source spelling")
    for char in value:
        if 32 <= ord(char) <= 126:
            continue
        if font_path is None or not (0xC0 <= ord(char) <= 0x17F and unicodedata.category(char).startswith("L")):
            raise ValueError("Unsupported label character: use printable ASCII or an explicit local font for Latin letters")
    return value.strip()


def validate(spec, font_path=None):
    if not isinstance(spec, dict) or not {"title", "unit", "unit_label", "groups"} <= set(spec):
        raise ValueError("Required fields: title, unit, unit_label, groups")
    if set(spec) - {"title", "unit", "unit_label", "groups", "colors", "placement", "shape"}:
        raise ValueError("Unknown specification field")
    title = label(spec["title"], 55, font_path)
    unit = spec["unit"]
    if type(unit) is not int or not 1 <= unit <= 1_000_000:
        raise ValueError("Unit must be a positive integer <= 1000000")
    unit_label = label(spec["unit_label"], 24, font_path)
    placement = spec.get("placement", "square")
    shape = spec.get("shape", "circle")
    if not isinstance(placement, str) or placement not in SIZES:
        raise ValueError("Unsupported placement; choose square, portrait or story")
    if not isinstance(shape, str) or shape not in SHAPES:
        raise ValueError("Unsupported mark shape; choose circle, square or diamond")
    groups = spec["groups"]
    if not isinstance(groups, list) or not 1 <= len(groups) <= 4:
        raise ValueError("Provide one to four groups")
    rows, seen = [], set()
    for group in groups:
        if not isinstance(group, dict) or set(group) != {"label", "value"}:
            raise ValueError("Each group must contain exactly label and value")
        name, value = label(group["label"], 30, font_path), group["value"]
        if name.casefold() in seen:
            raise ValueError("Group labels must be unique")
        seen.add(name.casefold())
        if type(value) is not int or value < 0 or value % unit:
            raise ValueError("Values must be nonnegative integers exactly divisible by unit; choose an exact unit or another chart")
        count = value // unit
        if count > 12:
            raise ValueError("At most 12 marks per group; choose an exact larger unit or another chart")
        rows.append({"label": name, "value": value, "marks": count})
    colors = spec.get("colors", DEFAULT)
    if not isinstance(colors, dict) or set(colors) != set(DEFAULT):
        raise ValueError("Colors must contain exactly background, text, mark")
    for color in colors.values():
        rgb(color)
    ratios = {"text": contrast(colors["text"], colors["background"]),
              "mark": contrast(colors["mark"], colors["background"])}
    if ratios["text"] < 4.5 or ratios["mark"] < 3:
        raise ValueError("Insufficient contrast: text >= 4.5:1 and marks >= 3:1")
    return title, unit, unit_label, rows, colors, ratios, placement, shape


def mark(draw, shape, cx, cy, fill):
    if shape == "circle":
        draw.ellipse((cx-25, cy-25, cx+25, cy+25), fill=fill)
    elif shape == "square":
        draw.rectangle((cx-25, cy-25, cx+25, cy+25), fill=fill)
    else:
        draw.polygon(((cx, cy-25), (cx+25, cy), (cx, cy+25), (cx-25, cy)), fill=fill)


def make_font(size, font_path, message):
    if font_path is None:
        return ImageFont.load_default(size=size)
    font = ImageFont.truetype(str(font_path), size=size)
    missing = font.getmask(chr(0x10FFFF))
    missing_signature = (missing.size, bytes(missing))
    for char in set(message) - {" "}:
        glyph = font.getmask(char)
        if glyph.getbbox() is None or (glyph.size, bytes(glyph)) == missing_signature:
            raise ValueError("Local font lacks a required glyph; choose a compatible font")
    return font


def render(spec, font_path=None, expected_size=None):
    title, unit, unit_label, rows, colors, ratios, placement, shape = validate(spec, font_path)
    size = SIZES[placement]
    width, height = size
    if expected_size is not None and (len(expected_size) != 2 or any(type(x) is not int or x <= 0 for x in expected_size)):
        raise ValueError("Expected dimensions must be two positive integers")
    exact_matches = None if expected_size is None else list(expected_size) == list(size)
    if exact_matches is False:
        raise ValueError("Exact requested dimensions do not match chosen preset; select another authorized renderer")
    margin_x = max(88, math.ceil(width * .08))
    margin_y = math.ceil(height * (.16 if placement == "story" else .08))
    safe = (margin_x, margin_y, width-margin_x, height-margin_y)
    content_h = 160 + 172*len(rows)
    if content_h > safe[3]-safe[1]:
        raise ValueError("Content cannot fit within safe bounds")
    top = (height-content_h)//2
    image = Image.new("RGB", size, colors["background"])
    draw = ImageDraw.Draw(image)
    bounds = []

    def write(x, y, message, start, minimum):
        for font_size in range(start, minimum - 1, -1):
            font = make_font(font_size, font_path, message)
            box = draw.textbbox((0, 0), message, font=font)
            tw, th = box[2]-box[0], box[3]-box[1]
            if tw <= safe[2]-x and th <= font_size+8:
                draw.text((x-box[0], y-box[1]), message, fill=colors["text"], font=font)
                bounds.append([x, y, x+tw, y+th])
                return
        raise ValueError("Text does not fit within readable layout; shorten its label")

    write(margin_x, top, title, 60, 40)
    legend = f"1 {shape} = {unit} {unit_label}"
    write(margin_x, top+77, legend, 44, 36)
    centers, bands = [], []
    for i, row in enumerate(rows):
        y = top+160+i*172
        write(margin_x, y, f'{row["label"]}: {row["value"]} {unit_label}', 46, 36)
        band = (0, y+65, width, y+122)
        # Independent comparison of actual decoded mark-band pixels against the
        # expected bounded shape pattern; text is outside the band.
        bands.append((band, row["marks"]))
        for j in range(row["marks"]):
            cx, cy = margin_x+25+j*70, y+93
            mark(draw, shape, cx, cy, colors["mark"])
            centers.append([cx, cy])
            bounds.append([cx-25, cy-25, cx+26, cy+26])
    if any(b[0]<safe[0] or b[1]<safe[1] or b[2]>safe[2] or b[3]>safe[3] for b in bounds):
        raise RuntimeError("Content bounds outside safe layout")
    out = io.BytesIO()
    image.save(out, format="PNG")
    payload = out.getvalue()
    with Image.open(io.BytesIO(payload)) as verified:
        verified.load()
        if verified.size != size or verified.format != "PNG":
            raise RuntimeError("Unexpected decoded image format or dimensions")
        for band, count in bands:
            expected = Image.new("RGB", (width, band[3]-band[1]), colors["background"])
            expected_draw = ImageDraw.Draw(expected)
            for j in range(count):
                mark(expected_draw, shape, margin_x+25+j*70, 28, colors["mark"])
            if ImageChops.difference(verified.crop(band), expected).getbbox():
                raise RuntimeError("Decoded mark band differs from expected count or geometry")
    alt = title + ". " + "; ".join(f'{r["label"]}: {r["value"]} {unit_label}' for r in rows) + f". {legend}."
    checks = {"decode_dimensions": "passed", "exact_requested_dimensions": "not_applicable" if exact_matches is None else "passed",
              "exact_mark_bands": "passed", "geometry_safe_bounds": "passed",
              "flat_palette_text_contrast": "passed", "flat_palette_mark_contrast": "passed",
              "actual_local_raster_contrast": "not_run", "spelling_and_legibility": "not_run",
              "crop_and_destination_overlays": "not_run", "mobile_preview": "not_run",
              "color_independent_meaning": "not_run", "reading_order": "not_run",
              "alt_text_semantic_review": "not_run", "source_fidelity_and_privacy": "not_run"}
    manifest = {
        "output_status": "rendered-draft", "format": "PNG", "placement": placement,
        "preset_dimensions": list(size), "requested_dimensions": list(expected_size) if expected_size is not None else None,
        "actual_dimensions": list(size), "width": width, "height": height, "byte_count": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest(), "groups": rows, "legend": legend, "shape": shape,
        "palette_contrast_ratios": ratios, "mark_centers": centers, "safe_bounds_px": list(safe),
        "content_bounds_px": bounds, "font_sha256": hashlib.sha256(Path(font_path).read_bytes()).hexdigest() if font_path else None,
        "checks": checks,
        "check_evidence": {"decode_dimensions": "Reopened actual PNG bytes", "exact_requested_dimensions": "No explicit exact dimensions supplied" if exact_matches is None else "Matches explicit request and decoded preset",
                           "exact_mark_bands": "Compared actual decoded bands against expected whole-mark pixels",
                           "geometry_safe_bounds": "Measured renderer text/mark bounds within draft safe area",
                           "flat_palette_text_contrast": ratios["text"], "flat_palette_mark_contrast": ratios["mark"]},
        "limitations": "Automatic draft checks are not visual review, destination overlay verification, or accessibility certification."
    }
    return payload, alt, manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--font", type=Path, help="Optional authorized local TrueType/OpenType font for Latin letters")
    parser.add_argument("--expected-size", type=int, nargs=2, metavar=("WIDTH", "HEIGHT"), help="Strict explicit requested size; mismatch fails before writing")
    args = parser.parse_args()
    created = False
    files = []
    try:
        with args.spec.open("rb") as source:
            raw = source.read(32_769)
        if len(raw) > 32_768:
            raise ValueError("Specification is too large")
        payload, alt, manifest = render(parse_spec(raw.decode("utf-8")), args.font, args.expected_size)
        args.output_dir.mkdir(exist_ok=False)
        created = True
        for name, data in (("pictograph.png", payload), ("alt-text.txt", (alt+"\n").encode()),
                           ("validation.json", (json.dumps(manifest, indent=2)+"\n").encode())):
            path = args.output_dir/name
            with path.open("xb") as f:
                files.append(path)
                f.write(data)
    except (OSError, ValueError, RuntimeError) as exc:
        if created:
            for path in files:
                try:
                    path.unlink()
                except OSError:
                    pass
            try:
                args.output_dir.rmdir()
            except OSError:
                pass
        parser.exit(1, f"Render failed: {exc}\n")
    print(f"Rendered {args.output_dir / 'pictograph.png'}; status rendered-draft, visual review required.")


if __name__ == "__main__":
    main()
