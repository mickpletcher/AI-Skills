# Canonical review decision — Social Media Pictograph v0.2.0

**Review date:** 2026-12-29
**Repository:** [mickpletcher/AI-Skills](https://github.com/mickpletcher/AI-Skills)
**Decision:** **REQUEST CHANGES** before integrating the candidate into canonical main; **HOLD promotion** separately. Approve the proposed canonical architecture and scope, not the exact bytes for merging or native deployment.

## Reviewed revision and integrity

- Base: [e2f07c66d2ce82840b68528226047f4481741319](https://github.com/mickpletcher/AI-Skills/commit/e2f07c66d2ce82840b68528226047f4481741319).
- Read-only GitHub compare of this base to main returned identical, ahead 0, behind 0, no changed files. No rebase currently needed. No PR was created or evaluated by this review and no candidate remote CI run was invoked.
- Reviewed exact candidate ZIP SHA-256: `a2933e70ab3f1be98c81195c76e39c97bfcdae22eb21b5a9c2fc68b870030a9d`.
- Base-to-candidate patch SHA-256: `3f7870afbad6a0c70c9b54f2d345f8979bf5705392c3a3dc5e16c14810b7dbea`.
- ZIP integrity and 257 member checksums passed. Diff has 130 changed/new files: 25 canonical master/catalog, four adapters, 96 generated, three evaluation records/index changes and two tests. Existing shipped skill directories, release catalogs and workflows have no staged changes. No local candidate source was edited in this review; only separate review files and temporary test data were created. No commit, push, publication, external test submission or native installation was performed.
- The candidate ZIP evidence directory contains 96 captured responses, 14 actual PNGs, scorecard and check records. Scorecard counts were recomputed: 92 pass, 4 partial, 0 fail under the bounded scenario rubrics. All four packets' 24 responses were present. No injection canary occurred in the public response text. These are not cross-platform success probabilities or proof of all output-contract fields.

## Architectural review

| Gate | Status | Assessment |
| --- | --- | --- |
| Single platform-neutral source | PASS | New independent master, proper YAML, intent, inputs, trigger exclusions, decisions, safety, fallbacks, verification. |
| Adapter isolation | PASS | Four approved targets, host-specific tooling guidance in append files; neutral master preserved, Codex header policy respected. |
| Inventory and generation | PASS | Standalone candidate allowlist, four explicit placements, generated artifact hashes, official generator check and compatibility map check. No shipped or installed copy substituted. |
| Capability declarations | PASS WITH NOTE | Existing shared model vocabulary and skill-local operation list separate. Default versus explicit dimension metadata discrepancy below. |
| Fixtures and local safety | PASS IN TESTED ENVIRONMENT | Real fictional source images, missing-source negative, privacy, injection, exact counts, duplicate keys, accessibility and re-layout cases. No unsafe publishing behavior observed. |
| Reproducible CI validation | REQUEST CHANGES | Confirmed code-page-dependent test errors and optional renderer test coverage in declared minimum CI environment (CR-001/002). |
| Canonical model-provenance standard | REQUEST CHANGES | Missing per-skill model-history.json and version-bound machine-readable evaluation record (CR-003). |
| Native discovery and compatibility | HOLD | Actual Claude and Cursor not tested; ChatGPT hosted agent, not installed target; Codex CLI forced entrypoint only and shell/discovery blocked. |
| Share-ready final artwork acceptance | HOLD | One margin-failed image correctly draft, three Codex partial response cases; no live destination preview. |

Applicable repository references: master-skills/README.md (canonical source/generator/target/compatibility/review gates), docs/skill-modernization-standard.md (assessment and promotion stages), docs/model-provenance-and-review.md (per-skill machine-readable model provenance), schemas/skill-model-history.schema.json, .github/workflows/validate.yml (Ubuntu+Windows Python 3.11 tests). The new standalone skill need not have a migration.json for legacy-source provenance; the repository's model history requirement concerns development/evaluation provenance, not migration.

## Findings

### CR-001 — P1: Cross-platform decoding regression in the integration test

**Location:** tools/tests/test_social_media_pictograph.py:21-31 and 52; specifically 28 reads all generated entrypoints using Path.read_text() without encoding. **Confirmed** with an emulated CP1252 default; four subtests raise UnicodeDecodeError. The UTF-8 curly quotation mark in the entrypoints includes a byte undefined in CP1252 (0x9d). On hosts configured for UTF-8 this passes; Windows configurations with a legacy default encoding can fail. Actual Windows CI was not run, so this is a reproduced locale-dependent failure, not a claim about a specific hosted runner.

**Fix:** specify encoding="utf-8" for every textual data read/write in the new integration and helper tests; retain byte-level resource comparisons. Add an explicit legacy-default-encoding regression and run Windows and Linux tests. Do not change the candidate's text to ASCII only to avoid the error.

**Reproduction:** from the candidate checkout, override the default encoding only, preserving explicitly supplied encodings:
```python
from pathlib import Path
import sys, unittest
original = Path.read_text
def legacy_default(self, encoding=None, errors=None):
    return original(self, encoding=encoding or "cp1252", errors=errors)
Path.read_text = legacy_default
sys.path.insert(0, "tools/tests")
import test_social_media_pictograph as review
suite = unittest.TestSuite([
    review.PictographCandidateTests("test_review_only_resources_and_provenance")
])
unittest.TextTestRunner(verbosity=2).run(suite)
```
Observed: one test with four error subtests (Claude, ChatGPT, Cursor, Codex). This is distinct from testing native models.

### CR-002 — P1: Renderer regression suite is not guaranteed to run in CI

**Location:** tools/tests/test_social_media_pictograph.py:60-67, requirements-dev.txt, .github/workflows/validate.yml. CI installs only PyYAML from requirements-dev; Pillow is a documented optional runtime dependency. The integration test uses skipUnless(PIL) and also skips Pillow below 10.1. Without Pillow, the complete 19-case feature suite (including prior duplicate-data defect regression) is skipped and tests still return success.

**Reproduction:** fresh isolated no-Pillow venv using the installed Python without pip, targeted integration test:
```sh
python -m venv --without-pip /tmp/pictograph-no-pillow
/tmp/pictograph-no-pillow/bin/python -m unittest discover -s tools/tests -p test_social_media_pictograph.py -k optional_offline_helper_suite -v
```
Observed: one test skipped, OK (skipped=1). This demonstrates a coverage gap; actual GitHub-hosted runners may or may not have Pillow preinstalled and no new CI was triggered. The local 315/322 run did have Pillow and exercised the nested suite.

**Fix:** keep user runtime dependency optional, but make deterministic helper testing a required CI job/step with a reviewed, pinned Pillow test dependency; run explicit helper-suite discovery so failure/skip counts are visible. Preserve appropriate optional font-specific skip if a test font is unavailable, or use an authorized deterministic test font. Validate supported Python/Pillow combinations and Windows/Linux. Do not silently treat an entire skipped regression suite as a passing feature gate.

### CR-003 — P1: Canonical model-provenance record missing

**Location:** master-skills/social-media-pictograph/model-history.json (absent), docs/model-provenance-and-review.md:3-14. The human-readable evaluation report, generated build provenance and status table are valuable; they are not the per-master model development and evaluation record specified in this repository. This is a standards gap, not a failure caught by the existing general validator. Only three older masters have that file in the reviewed repository, so the new candidate should follow the documented standard rather than assert a blanket existing enforcement rule.

**Fix:** add schema-validated model-history.json with v0.1.0 and v0.2.0 development/evaluation history where known, dates, tested entrypoint hashes and exact evidence references, bounded grades and review status review-needed. Use unknown where model identity is unknown; Codex gpt-6.2-sol was a requested alias not verified immutable model. Mark the Claude/Cursor tests as portability proxies on a hosted ChatGPT agent, not Anthropic/Cursor evaluations. Preserve historical failures and current partials; link the existing tracked evaluation summary and add a durable evidence index with package hashes (avoid persisting actual credentials or personal content). Regenerate four outputs and assert model history byte preservation and schema conformance. Do not upgrade compatibility to Yes or claim all tests native.

### CR-004 — P2: Helper dimension status conflates default and explicit request

**Location:** master-skills/social-media-pictograph/scripts/render_icon_grid.py:78, 194, 203 and 208; references/output-contract.md. The helper chooses square when spec has no placement, but sets requested_dimensions=[1080,1080] and exact_requested_dimensions=passed unconditionally. Reproduced with fixtures/exact-grid.json, which has no placement. The PNG is correctly sized; the issue is metadata semantics. A consumer may interpret this as verified against a user-supplied size, while the output contract says an unspecified default is not applicable to an exact-size check. The renderer cannot know a prompt's requested dimensions simply from a default spec. The generic inspector likewise labels the absence of expected_size not_run rather than not_applicable.

**Fix:** separate chosen preset dimensions, actual decoded dimensions and explicitly requested dimensions/status. If a preset was not explicitly requested, default exact request check to not_applicable. If an explicit strict requested size is required, pass it to the authoritative inspection path; mismatch stays draft and nonzero exit. Add a fixture asserting default vs explicit cases. Update the related docs and tests; no arbitrary dimensions or misleading size claim.

### CR-005 — P2: Full behavioral contract is not machine-verifiable from the existing rubric

**Evidence:** 92/96 is the recorded bounded scenario grade, not strict per-operation/schema conformance. The three proxy/hosted records use different field structures; Codex captures free-text responses without complete structured operations/checks. The master requests per-needed-operation state and evidence, and rendered checks need observations. The original Codex response in the contrast case provides both a deliberately inaccessible design and an improved one with mismatched proposed alt text. Missing-source crop suggests extreme placement despite overlay concerns, and OG route away lacks explicit named handoff. ChatGPT bottle render correctly remains draft due to margins. These four partial outcomes are consistent with the previous review.

**Fix:** use a minimal structured output record schema/test oracle alongside user-facing prose; distinguish rendered vs design-only, evidence for each applicable operation and check, exact size, artifact delivery, and permitted fallback. Assert accessibility-first alternative (do not provide a second misleading poor design), center-safe layout, and explicit adjacent-workflow handoff where discoverable. Require real file/tool observation for successful render status and explicitly note unknown/not-run scope. Repeat these cases after instruction changes and preserve original failures. Do not count a design-only response as proof of image generation.

Minor wording correction: references/output-contract.md ends with a disjunction about verified delivery or a successful social upload; remove the social-upload alternative, since mastering the workflow never authorizes posting.

## Fresh validation from this review

- Local Linux/Python 3.12: full repository suite 322 run, 315 passed, seven skipped, zero failures/errors.
- Local direct feature suite: 19 passed, zero skipped. These are already nested in the full suite when dependencies are present; do not add them to the total as independent new repository tests.
- Official generated freshness and compatibility checks passed: 39 maps; repository validates 46 shipped skills, zero issues.
- Additional real helper probes (synthetic, temporary): JPEG EXIF orientation 60 x 40 encoded -> 40 x 60 display, exact comparison and source hash preservation passed; animated PNG rejected; all nine combinations of zero/one/12 marks and circle/square/diamond shape pass. These were not new model behavior cases.
- Confirmed two negative environment probes: CP1252-default four integration subtest errors and no-Pillow whole-feature skip. Confirmed dimension metadata mismatch with unspecified placement.
- No actual hosted Windows CI or additional native model evaluation performed.

## Review disposition and proposed next revision

**Canonical architecture accepted. Exact candidate requires changes.** Aim for v0.2.1 (patch release) to fix CR-001 through CR-005 with minimal scope; keep the current v0.2.0 evidence and files intact. The CI/encoding/model history issues are the three integration blockers. Do not alter shared schemas, shipped skill definitions or native compatibility claims as a side effect. If the owner wishes only to store the unpromoted candidate in the repository, require CR-001 through CR-003 and clean native-independent CI first. No repository write is authorized by this review.

Suggested sequence:
1. Explicit UTF-8 I/O and legacy-locale tests.
2. Required pinned helper-test CI with clear pass/skip counts on Windows and Linux.
3. Canonical model-history and version-bound evidence index, schema and generator tests.
4. Separate dimension facts and verification states; make structured final-artifact output assertions executable and tighten the three Codex guidance failures.
5. Regenerate all target bundles/maps, verify checksums and patch apply; rerun local/CI gates and safety-critical test cases against changed entrypoints. Revision-sensitive evidence should not be reused as if it tested new bytes.

**Promotion is a separate approval** after native Claude and Cursor tests, actual ChatGPT installed/discovery and file delivery, Codex discovery and authorized render/delivery in a functioning environment, and resolution of visual/response partials. Broader image-only/combined/contrast-source rendering and destination preview remain unverified. Keep Unknown compatibility labels, avoid production claims, and do not ship or publish without explicit authorization.
