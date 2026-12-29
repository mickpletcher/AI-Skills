# Optional local helpers

## Exact-count PNG grid

Use `scripts/render_icon_grid.py` for grounded integer values. Requires Python 3.10+ and Pillow 10.1+; no network, external credentials or automatic package install. Use available dependencies or ask; never bypass execution restrictions. This creates new original raster charts, not photo edits.

Input: strict JSON object with title, positive integer unit, unit_label, and one to four groups containing unique label and nonnegative integer value. Values must be exactly divisible by unit, with at most 12 marks per group. Zero has an explicit label and no marks. Reject duplicate keys at any depth, non-finite constants, negative/fractional/unknown/boolean/nondivisible values, and unsupported fields. No hybrid remainder pictogram; select another chart or clarify an exact unit. Labels must fit without truncation.

Optional fields:
- `placement`: square (1080 x 1080, default), portrait (1080 x 1350), story (1080 x 1920). Re-layout independently; story reserves 16% top/bottom draft margins, not verified destination overlays. Landscape and arbitrary exact sizes require another authorized renderer.
- `shape`: circle (default), square, diamond. Uniform geometry within one graphic; label and legend carry meaning. Not a semantic icon library.
- `colors`: exactly background, text, mark as #RRGGBB. Text contrast ≥4.5:1 and mark contrast ≥3:1; reject insufficient flat-palette contrast.

Default labels use printable ASCII. An explicitly authorized local TrueType/OpenType font with `--font` supports NFC-normalized Latin-1/Latin Extended-A letters where the glyph exists. Reject missing glyphs, control characters, complex scripts or unsupported content; use another verified renderer for broad multilingual typography. Do not auto-download fonts or imply global Unicode coverage. The optional local font file hash is recorded; verify font rights and actual lettering.

Run from the skill directory using a new destination whose parent exists:

```sh
python scripts/render_icon_grid.py --spec fixtures/exact-grid.json --output-dir /tmp/pictograph-square
python scripts/render_icon_grid.py --spec fixtures/story-grid.json --output-dir /tmp/pictograph-story
```

Use optional `--expected-size WIDTH HEIGHT` only for an explicit strict user request. A mismatch with the preset rejects before creating output; select an appropriate authorized renderer. The manifest separates preset, requested (null if not explicit) and actual decoded dimensions. An unspecified exact-size check is not_applicable. Success writes pictograph.png, alt-text.txt and validation.json. Decode/dimensions, exact mark-band pixel geometry, flat-palette ratios and bounds are checked. Manifest status is rendered-draft because semantic, actual local raster contrast, visual/mobile, crop/destination overlays, reading order, color-independent meaning and privacy reviews are not automated. Verify actual final raster and update the user-facing status only after applicable critical checks pass. Same-environment determinism is checked; no cross-font/Pillow/version guarantee. New output directory and exclusive writes prevent overwrites; cleanup of owned partial files is attempted on errors, interrupted runs are not success.

## General PNG/JPEG inspection

Use `scripts/inspect_raster.py INPUT [--expected-size WIDTH HEIGHT] [--preview-dir NEW_DIRECTORY]` to decode a local PNG/JPEG, record byte count, SHA-256, encoded and display-oriented dimensions (respect EXIF orientation), and compare a strict exact requested display size. The tool rejects animated/unsupported formats and bounded byte/pixel excess. It reports a failed dimension check and nonzero exit when mismatched, and not_applicable when no explicit size is supplied. It optionally creates 360px-wide (or smaller if original is smaller) and grayscale thumbnails for human inspection. It never changes the original. White compositing is for review thumbnails only; actual destination background may differ. Decoded integer and floating-point sample modes (including 16-bit grayscale PNG) are rejected when previews are requested, before creating any preview directory or files: direct Pillow conversion can clip samples and materially misrepresent the source. Metadata-only inspection remains supported for these modes; it does not establish contrast or visual review. Use a separately authorized, correctly color-managed 8-bit sRGB review copy for previews, or leave applicable visual checks not_run.

```sh
python scripts/inspect_raster.py /tmp/pictograph-story/pictograph.png --expected-size 1080 1920 --preview-dir /tmp/pictograph-story-preview
```

A preview file is not evidence of a visual check. The helper reports actual local raster contrast, spelling, privacy, source fidelity, reading order, color-independent meaning and alt-text review as not_run. Inspect the rendered artifact, not just proposed palette or prompt; report measured or sampled values and limitations. It does not certify accessibility or check live platform limits.

## Local raster contrast samples

For an existing PNG/JPEG, when authorized Python/Pillow is available, measure explicitly selected opaque interior-pixel pairs in the actual display-oriented raster. Inspect the full image first. Sample each distinct text and meaningful mark against its *immediate* background (including nested icons and the weakest relevant local area); do not choose antialiased edges or compare a nested mark to the page background. For gradients/photos choose an opaque solid panel or multiple representative worst-area pairs. A failed sample cannot be averaged away. The helper never alters the image or certifies visual completeness. Embedded ICC profiles, transparent sample points, and decoded integer or floating-point sample modes (including 16-bit grayscale PNG) fail closed. Direct conversion of 16-bit grayscale samples to RGBA can clip rather than scale and produce a false contrast pass. Use a separately authorized, correctly color-managed 8-bit sRGB review copy/composited actual image with its own hash, or state not_run. Do not silently normalize or stretch the pixel range.

A UTF-8 JSON array of objects with label, kind ("text" or "mark"), foreground and background ([x,y] in decoded display orientation) records the sample selection. Example: [{"label":"Headline","kind":"text","foreground":[55,55],"background":[80,80]}]. Select real coordinates, not these illustration values.

From the skill directory: python scripts/measure_raster_contrast.py /path/to/pictograph.png --samples /path/to/selected-pairs.json

Exit 0 means all submitted pairs reach their threshold, 1 means at least one fails, 2 means invalid input. The report records the image SHA-256, actual dimensions, RGB samples, ratios, thresholds and minimum ratio by kind. Preserve it with the reviewed artifact. If any relevant pair fails (text < 4.5:1 or mark < 3:1), revise the actual artwork and remeasure the replacement or retain rendered-draft. Do not claim a full contrast review from one sample or a palette calculation alone.
