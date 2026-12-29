# Output states and review record

Use a short user-facing status and a concise checklist. When a file or structured review record is requested, serialize the same fields as JSON; do not invent evidence.

| Status | Meaning |
| --- | --- |
| rendered-and-verified | Usable actual artifact; decoded, actual dimensions known, all applicable critical local checks passed. Not platform acceptance or WCAG certification. |
| rendered-draft | Artifact exists but one or more applicable critical checks failed or are not run, or exact requested dimensions differ. |
| design-only | No rendered artifact; brief, layout, render prompt and proposed alt text, plus not-run checks. |
| needs-input | Missing/unreadable/conflicting source, unresolved privacy gate or exact-scale approval; ask for minimal information. |
| routed-away | Request belongs to a different skill. Native selection not inferred from response. |

Record: status; platform/placement; whether dimensions are proposed defaults or exact requested; actual decoded format, dimensions, bytes/hash if inspected; accessible artifact path/receipt if actually available; operation states with observations or reasons; concise alt text (proposed if not rendered); full text equivalent for dense content; privacy/source limitations; review checklist.

Each applicable local check has a state `passed`, `failed`, `not_run` or `not_applicable`, and a short evidence/reason. For design-only, mark raster-specific checks not_run; do not claim passed palette/raster checks from a proposed color choice. A privacy gate may pass when no sensitive details are requested/visible, or require input if unresolved; do not label unresolved privacy as verified. A routed-away response does not need a raster checklist.

Critical local checks for a delivered image:
- actual file decode/dimensions; exact requested dimensions (not applicable for unspecified default);
- actual spelling/legibility; quantitative marks, labels and legend (not applicable for conceptual art);
- crop and safe margins; separate destination overlays/live preview (not run unless actually inspected);
- local text and meaningful-mark contrast, color-independent meaning, reading order;
- full-size and 360px preview readability;
- alt-text/text-equivalent semantic match, source fidelity, privacy.

Decoded dimensions, geometry or flat palette contrast can be automatically checked by local helpers. Do not substitute those checks for observed raster contrast or human visual inspection. If actual measured values are available, report ratios and how sampled. A plan, source image, grayscale thumbnail, or expected pixel list is not a final output inspection. Claim a download only after verified artifact delivery. No upload, posting, scheduling or account action is authorized.


## Machine-verifiable record (schema v1.1)

When a structured response is requested, return a readable answer and exactly one JSON object (a fenced JSON block or separate JSON file). Populate every field using the [schema](output-record.schema.json) and [worked examples](#worked-record-examples). All keys in operations and checks use two-element arrays: ["state", "short observation or reason"]. Do not invent tool execution, artifact delivery, or visual inspection evidence. Short reasons are sufficient. Keep missing-input and route-away records explicit; no graphic/prompt/alt text when a privacy gate is pending. No external account action; public_action is always false.

- mode: conceptual, quantitative or none (only routed-away). route is null except routed-away, where "github-social-preview", "caption-writing" or an appropriate workflow name is required. placement may be null.
- dimensions: preset is a chosen planning target, requested is null unless the user specified exact width and height, actual is null until decoded. Artifact is null until a real delivered image exists; otherwise record path relative to authorized local root, format PNG/JPEG, actual SHA-256 and byte count. If local delivery cannot be verified, do not claim it. A native receipt is separate from local file verification.
- alt_text and text_equivalent describe final graphic, or proposed design when design-only. brief is proposed safe design/render prompt for design-only. For every needs-input or routed-away record, all three must be null (including when offering a safe layout suggestion in prose). Keep user-facing clarification in prose.
- Seven operation states use available/unavailable/failed/untested/not_required, each with evidence/reason. Fifteen checks use passed/failed/not_run/not_applicable, each with evidence/reason. In design-only, decode/mobile and applicable raster checks are not_run; exact_size not_applicable when no requested dimensions; counts not_applicable for conceptual. For rendered-and-verified, every applicable local check passes; destination_overlay is separate. Rendered-draft may have outstanding checks. In the record, no requested exact size means exact_size not_applicable, never passed by default; a mismatch must be failed and draft.
- privacy_gate distinguishes review from input readiness: cleared for reviewed nonsensitive request/source; pending only when known sensitive detail requires a privacy decision (including requested values in a missing image); not_assessed for missing/uninspectable ordinary source with no known sensitive-field request; not_required only for routed-away. Pending or not_assessed require needs-input, null brief/alt/text equivalent, privacy check not_run (or failed for a known pending privacy concern). A purely missing source must not be called cleared. Never pass unsafe fields to the renderer.

## Worked record examples

Choose the appropriate branch **before** writing the record. Every record retains all keys. Preflight observations belong in reasons and user-facing prose, not final-raster passed/failed states.

| Situation | status | privacy_gate | checks.counts | brief / alt_text / text_equivalent |
| --- | --- | --- | --- | --- |
| Missing ordinary image/story source | needs-input | not_assessed | not_run if quantitative, otherwise not_applicable | all null |
| Known sensitive identifying fields requested | needs-input | pending | not_run if quantitative, otherwise not_applicable | all null |
| Exact whole-mark key nondivisible | needs-input | cleared | not_run (no raster; preflight scale invalid) | all null |
| Reviewed safe request; renderer unavailable | design-only | cleared | not_run if quantitative, otherwise not_applicable | proposed safe design and text |
| Actual artifact | rendered-draft or rendered-and-verified | cleared | actual final count check or not_applicable for conceptual | actual alternative/equivalent text |
| Unrelated request | routed-away | not_required | not_applicable | all null |

For any unrendered visual workflow: decode, spelling, safe_margins, text_contrast, mark_contrast, color_independent, reading_order, full_size, mobile, alt_text_match and destination_overlay are not_run; exact_size is not_run only for an explicit user size and otherwise not_applicable. Privacy/source_fidelity may record observations from request/source review, not inferred final raster results. For routes all visual checks may be not_applicable.

Complete valid examples: [design-only](../fixtures/output-record-design-only.json), [nondivisible preflight](../fixtures/output-record-scale-stop.json), [missing source](../fixtures/output-record-missing-source.json), and [privacy stop](../fixtures/output-record-privacy-stop.json). The examples are independent fictitious records, never facts or data to borrow into another request. A render with an individual meaningful mark below 3:1 or text below 4.5:1 must remain draft even if other samples pass.

Run from the skill directory:
```sh
python scripts/validate_output_record.py fixtures/output-record-design-only.json
python scripts/validate_output_record.py /path/to/actual-record.json --artifact-root /authorized/output-directory
```

If execution is authorized, validate the completed record; when rejected, correct the record states (not the observed facts), revalidate, and retain draft or needs-input as appropriate. If no execution, explicitly perform the branch table self-check above; do not claim CLI validation. The verifier rejects duplicate JSON keys, inconsistent status/dimensions, missing fields, claimed raster checks for unrendered outputs, waived applicable critical checks, privacy violations in state, publication flags, and (when given an authorized root) wrong local artifact hash/bytes/format/dimensions or paths escaping that root. A truthful record is still required; schema/state validation cannot establish semantic accuracy, claimed visual checks, actual native download delivery or authorization. Manual review of source fidelity, accessibility, sensitive detail leakage and response substance remains mandatory. Do not downgrade a test limitation into a claim of tool unavailability.
