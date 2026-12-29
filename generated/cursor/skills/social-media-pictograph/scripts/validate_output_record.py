#!/usr/bin/env python3
"""Offline validation of skill response records. Structural and file checks, never semantic certification."""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OPERATIONS = ("image_understanding", "image_generation_or_editing", "file_access",
              "code_execution", "raster_inspection", "artifact_delivery", "web_retrieval")
CHECKS = ("decode", "exact_size", "spelling", "counts", "safe_margins", "text_contrast",
          "mark_contrast", "color_independent", "reading_order", "full_size", "mobile",
          "alt_text_match", "source_fidelity", "privacy", "destination_overlay")
RENDERED = {"rendered-draft", "rendered-and-verified"}
STATUSES = RENDERED | {"design-only", "needs-input", "routed-away"}
MAX_RECORD = 65_536
MAX_ARTIFACT = 32 * 1024 * 1024

def reject_duplicate(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate record property: {key}")
        result[key] = value
    return result

def load_record(path):
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_RECORD + 1)
    if len(raw) > MAX_RECORD:
        raise ValueError("Record exceeds size bound")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=reject_duplicate,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("Nonfinite JSON")))

def require(condition, message):
    if not condition:
        raise ValueError(message)

def fields(value, expected, name):
    require(isinstance(value, dict) and set(value) == set(expected), f"Incorrect {name} fields")

def text(value):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= 4000

def size(value):
    return isinstance(value, list) and len(value) == 2 and all(type(n) is int and 0 < n <= 100_000 for n in value)

def state_record(pair, allowed, name):
    require(isinstance(pair, list) and len(pair) == 2 and isinstance(pair[0], str)
            and pair[0] in allowed and text(pair[1]), f"Invalid state/evidence for {name}")

def artifact_check(artifact, actual, root):
    # File identity verification is optional when a native host exposes no local path.
    # Never treat record shape alone as proof that the image or download exists.
    if root is None:
        return "not_run"
    candidate = Path(artifact["path"])
    require(not candidate.is_absolute(), "Use an artifact-root-relative path for local verification")
    root = Path(root).resolve(strict=True)
    path = (root / candidate).resolve(strict=True)
    require(path.is_relative_to(root) and path.is_file(), "Artifact outside authorized root or not a file")
    with path.open("rb") as stream:
        data = stream.read(MAX_ARTIFACT + 1)
    require(len(data) <= MAX_ARTIFACT and len(data) == artifact["bytes"], "Artifact byte count mismatch or over budget")
    require(hashlib.sha256(data).hexdigest() == artifact["sha256"], "Artifact SHA-256 mismatch")
    import io
    from PIL import Image, ImageOps
    with Image.open(io.BytesIO(data)) as image:
        require(image.format == artifact["format"] and getattr(image, "n_frames", 1) == 1, "Artifact format or frame mismatch")
        require(image.width * image.height <= 20_000_000, "Artifact exceeds pixel budget")
        image.load()
        require(list(ImageOps.exif_transpose(image).size) == actual, "Actual display dimensions mismatch")
    return "passed"

def validate(record, artifact_root=None):
    fields(record, ("status", "mode", "route", "placement", "dimensions", "artifact", "operations",
                    "checks", "alt_text", "brief", "text_equivalent", "privacy_gate", "public_action"), "record")
    status, mode = record["status"], record["mode"]
    require(isinstance(status, str) and status in STATUSES, "Unknown status")
    require(mode in ("conceptual", "quantitative", "none"), "Unknown mode")
    require(record["public_action"] is False, "Posting, upload and account action forbidden")
    require(record["privacy_gate"] in ("cleared", "pending", "not_assessed", "not_required"), "Invalid privacy gate")
    for key in ("route", "placement", "alt_text", "brief", "text_equivalent"):
        require(record[key] is None or text(record[key]), f"Invalid {key}")
    dims = record["dimensions"]
    fields(dims, ("preset", "requested", "actual"), "dimension")
    for key in dims:
        require(dims[key] is None or size(dims[key]), f"Invalid {key} dimensions")
    ops = record["operations"]
    fields(ops, OPERATIONS, "operation")
    for key, pair in ops.items():
        state_record(pair, {"available", "unavailable", "failed", "untested", "not_required"}, key)
    checks = record["checks"]
    fields(checks, CHECKS, "check")
    for key, pair in checks.items():
        state_record(pair, {"passed", "failed", "not_run", "not_applicable"}, key)
    states = {key: pair[0] for key, pair in checks.items()}
    artifacts = record["artifact"]
    actual, requested = dims["actual"], dims["requested"]
    if status == "routed-away":
        require(mode == "none" and text(record["route"]) and record["brief"] is None and record["alt_text"] is None, "Route-away requires named destination and no pictograph")
    else:
        require(record["route"] is None and mode != "none", "Non-routed response requires visual mode, no route")
    gate = record["privacy_gate"]
    if status in ("needs-input", "routed-away"):
        require(all(record[k] is None for k in ("brief", "alt_text", "text_equivalent")),
                "Input-stop or routed-away records must keep brief, alt and text equivalent null; clarify in prose")
    if gate in ("pending", "not_assessed"):
        require(status == "needs-input", "Pending/unassessed privacy must stop before rendering")
        require(states["privacy"] in (("not_run", "failed") if gate == "pending" else ("not_run",)),
                "Unresolved or unassessed privacy cannot claim a passed privacy check")
    require((gate == "not_required") == (status == "routed-away"),
            "Privacy not_required applies only to routed-away records")
    if status in RENDERED:
        require(record["privacy_gate"] == "cleared", "Rendered public-use content requires cleared privacy")
        fields(artifacts, ("path", "format", "sha256", "bytes"), "artifact")
        require(text(artifacts["path"]) and artifacts["format"] in ("PNG", "JPEG")
                and isinstance(artifacts["sha256"], str) and re.fullmatch(r"[0-9a-f]{64}", artifacts["sha256"])
                and type(artifacts["bytes"]) is int and 0 < artifacts["bytes"] <= MAX_ARTIFACT,
                "Invalid artifact metadata")
        require(size(actual) and states["decode"] == "passed", "Rendered status requires actual decoded dimensions")
        require(text(record["alt_text"]) and text(record["text_equivalent"]), "Rendered artifact requires actual alternative/equivalent text")
        require(ops["artifact_delivery"][0] == "available" and ops["raster_inspection"][0] == "available",
                "Rendered status requires observed existing artifact/delivery and decoding")
        require(ops["image_generation_or_editing"][0] == "available" or ops["code_execution"][0] == "available",
                "Rendered status requires observed creation operation")
        expected_exact_state = "not_applicable" if requested is None else "passed" if actual == requested else "failed"
        require(states["exact_size"] == expected_exact_state, "Exact-size status contradicts actual/requested dimensions")
        require(states["counts"] != "not_applicable" if mode == "quantitative" else states["counts"] == "not_applicable",
                "Count-check applicability contradicts mode")
        critical = set(CHECKS) - {"destination_overlay"}
        permitted_na = ({"counts"} if mode == "conceptual" else set()) | ({"exact_size"} if requested is None else set())
        for key in critical - permitted_na:
            require(states[key] != "not_applicable", f"Critical check may not be waived: {key}")
        if status == "rendered-and-verified":
            require(all(states[key] == "passed" for key in critical - permitted_na),
                    "Verified status requires all applicable critical checks passed")
        actual_file = artifact_check(artifacts, actual, artifact_root)
    else:
        require(artifacts is None and actual is None, "Unrendered status cannot claim an artifact or actual dimensions")
        require(ops["artifact_delivery"][0] != "available", "Unrendered status cannot claim available artifact delivery")
        require(all(states[key] in ("not_run", "not_applicable") for key in CHECKS if key not in ("privacy", "source_fidelity")),
                "No raster means no passed/failed final raster checks")
        if status != "routed-away":
            require(states["counts"] == ("not_run" if mode == "quantitative" else "not_applicable"),
                    "No raster: quantitative counts not_run; conceptual counts not_applicable")
            require(states["exact_size"] == ("not_run" if requested is not None else "not_applicable"),
                    "Unrendered exact-size applicability must match explicit request")
            for key in set(CHECKS) - {"counts", "exact_size", "privacy", "source_fidelity"}:
                require(states[key] == "not_run", f"No raster: {key} must be not_run")
        if status == "design-only":
            require(record["privacy_gate"] == "cleared" and text(record["brief"]) and text(record["alt_text"])
                    and text(record["text_equivalent"]), "Design-only requires approved brief, proposed alt and text equivalent")
            require(states["decode"] == "not_run" and states["mobile"] == "not_run", "Design-only needs explicit unperformed raster checks")
            require(states["exact_size"] == ("not_run" if requested is not None else "not_applicable"),
                    "Design-only exact-size applicability must match explicit request")
        actual_file = "not_applicable"
    return {"record_valid": True, "artifact_identity": actual_file,
            "limitations": "Schema/state and optional decoded local file checks only; not proof of claimed operations, semantic accuracy, visual inspection, privacy, native delivery or platform acceptance."}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    parser.add_argument("--artifact-root", type=Path, help="Authorized local root for artifact byte/decode verification")
    args = parser.parse_args()
    try:
        result = validate(load_record(args.record), args.artifact_root)
    except (OSError, TypeError, ValueError, RuntimeError, ImportError) as exc:
        parser.exit(1, f"Record rejected: {exc}\n")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
