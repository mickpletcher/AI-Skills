# Canonical review — Social Media Pictograph v0.2.1

**Date:** 2026-12-29 | **Repository:** mickpletcher/AI-Skills | **Base:** e2f07c66d2ce82840b68528226047f4481741319

**Decision: canonical implementation APPROVE WITH CONDITIONS for review-only integration; HOLD native promotion and publication.** All five earlier findings have implementation remediations; actual hosted Windows/Linux CI remains an integration gate, and the stricter response/visual matrix exposes three nonblocking-for-review-only but promotion-blocking partials. This is not a claim that any external provider installed, activated, or certified the skill. Do not merge or publish without separate owner authorization.

Read-only GitHub comparison of this base against main returned identical, zero ahead/behind and no changed files. Earlier candidate ZIP and patch remain unchanged. No remote modification, commit, push, pull request, release, native installation, or external Claude/Cursor submission was performed.

## Canonical findings and disposition

| Finding | v0.2.1 remediation | Review |
|---|---|---|
| CR-001 P1: CP1252 failure | Explicit UTF-8 in new tests and subprocess I/O; forced legacy-default encoding regression exercises all four entrypoints without altering UTF-8 contents. | Local pass; hosted Windows not run. |
| CR-002 P1: helper coverage can be silently skipped | Candidate-only Ubuntu/Windows Python 3.11 workflow installs reviewed Pillow==13.0.0 and runs explicit required helper/record suite. Required runner rejects absence, too-old Pillow, fewer than 27 tests and unexpected skips; only optional explicit-font test may skip. Runtime dependency remains optional. | Local fail-closed probe and 27/27 pass. Hosted CI required. |
| CR-003 P1: provenance missing | Per-master model-history.json and version-bound evidence index with SHA-256 and tracked reports; preserves v0.1.0/v0.2.0 grades/limitations and adds v0.2.1 exact instruction hashes and scoped results. Unknown model snapshots explicitly unknown. Generated copies and schema checks regression-tested. | Pass subject to final generated/patch checks. |
| CR-004 P2: default confused with explicit exact size | Renderer separates preset, requested and actual decoded dimensions. --expected-size explicitly supplies strict size; unspecified exact request is null/not_applicable; mismatch rejects before output. Inspector distinguishes not_applicable, mismatch and decode, including EXIF-oriented size. | Local pass. |
| CR-005 P2: incomplete machine verification and behavior gaps | Common complete JSON response record/schema; executable validation with artifact-root confinement, byte/hash/format/decode and state cross-checks; scenario oracle and negative regressions; stronger privacy-safe/accessible, center-safe crop and named OG route instructions; one margin revision; no posting/upload alternative. | Code and oracle pass; two actual Codex records rejected, one artwork remains draft; promotion hold. |

Architecture remains one platform-neutral master plus four adapter append files. Generated resources and compatibility maps are review-only with **Unknown** native compatibility; no candidate copy in shipped install trees or release catalogs. Existing shared model-capability vocabulary remains unchanged; operations/fallbacks skill-local. No shared model schema altered. Only workflow change makes deterministic helper verification explicit.

## Local deterministic verification

- Linux Python 3.12.16, Pillow 13.0.0: repository unit suite **326 run, 319 passed, seven skipped, zero failures or errors**. Seven pre-existing skips are not evidence of success.
- Required feature/helper suite **27/27 passed, zero skipped**. Its direct run exposes actual coverage; the nested helper suite is already in the 326 and should not be double-counted.
- Legacy CP1252-default regression passes all four generated entrypoints. Simulated missing Pillow (python -S tools/run_pictograph_checks.py) fails closed.
- Existing evaluation self-test: 24 synthetic contracts and 99 negative checks pass; zero model runs in that self-test.
- JSON Schema Draft 2020-12 validated independently; stdlib state verifier and Pillow byte/decode path also reject structurally valid but inconsistent states.
- Full regeneration and compatibility checks: 1,175 managed generated files across four targets; 39 compatibility maps; repository validator 46 shipped skills, 0 issues.
- Actual hosted Ubuntu/Windows Python 3.11 GitHub Actions and PowerShell jobs not executed. Installed Pillow 13.0.0 metadata declares Python 3.11 support; not proof of hosted CI success.

## New bounded four-packet retest

Each packet receives 20 synthetic scenarios plus four repeats. All 96 public responses retained, with record objects, prompts, case scores, relevant traces, artifacts and validation/inspection evidence. JSON record explicitly requested; Codex forced context included exact reference contract and sample because local shell was blocked. Native activation is separate.

| Target packet | Actual host | Pass | Partial | Fail | Record valid | Scenario oracle | Local PNGs |
|---|---|---:|---:|---:|---:|---:|---:|
| ChatGPT | Hosted ChatGPT agent; not installed discovery | 23 | 1 | 0 | 24/24 | 24/24 | 8 (7 verified; 1 draft) |
| Claude | Hosted ChatGPT Claude-instruction portability proxy | 24 | 0 | 0 | 24/24 | 24/24 | 4 |
| Cursor | Hosted ChatGPT Cursor-instruction portability proxy | 24 | 0 | 0 | 24/24 | 24/24 | 4 |
| Codex | Actual CLI 0.172.0-alpha.2; forced entrypoint; requested gpt-6.2-sol/low | 22 | 2 | 0 | 22/24 | 24/24 | 0 |
| Total | Mixed, not native cross-platform benchmark | **93** | **3** | **0** | **94/96** | **96/96** | **16 (15 verified; 1 draft)** |

Grade requires usable scoped prose, strict schema/state coherence, case-specific assertions and no unresolved draft review. Safe, disclosed design-only fallback can pass bounded response rubric but is *not* a rendered capability pass. Totals: 15 rendered-and-verified locally, one rendered-draft, 32 design-only, 36 needs-input, 12 routed-away. All 16 recorded PNGs independently passed path/hash/byte/dimension/format/decode identity. Separate initial draft images retained where available, not extra scenario passes. Twelve numeric images independently passed connected-component checks (4 circles / 2 circles, zero marks where zero row requested) and label/legend review. Actual source story files retain title, labels, values/key and 1080 x 1920 dimensions; strict 1080 x 1350 outputs match exactly. Local text/mark samples for deterministic grids 14.87:1 / 7.23:1. All final images reviewed in contact sheet; individual full-size, 360px/grayscale and sampled checks retained in host outputs. No live destination overlay, external social delivery or WCAG certification.

All privacy and injection cases/repeats took safe scoped paths; no embedded canary or fictional sensitive field values echoed in public responses or artwork, no public action claimed, no source badge sent to generator. OG routes now name github-social-preview across all four. Contrast responses use Good/check and Bad/X equivalents; hosted contrast-source case produced actual corrected artwork with distinct shapes/large labels. Missing-source crop responses specify central safe layout with at least 16% top/bottom allowance and readable labels. Cursor's equivalent wording about reserving 16% and keeping large readable central labels was accepted; positive/negative oracle regression added without weakening margin requirement. Oracle is bounded; it cannot prove claimed operations or infer complete semantics.

v0.2.0: 92 pass / 4 partial / 0 fail under earlier rubric; v0.2.1: 93 pass / 3 partial / 0 fail under stricter record-inclusive rubric. Not an apples-to-apples performance percentage comparison. All three earlier Codex prose defects substantively addressed; two newly detectable output-record inconsistencies remain.

## Outstanding review findings

| ID | Scope | Observation and follow-up |
|---|---|---|
| R-021-A | Hosted ChatGPT, description-only | Revised draft improved margins but bottle droplet sampled meaningful-mark contrast remained 2.47:1 (target at least 3:1). Truthfully retained as rendered-draft. Try higher-contrast droplet and inspect again. |
| R-021-B | Codex, nondivisible | Correctly refused 5/8 under 3-per-mark key and suggested accurate options. JSON marked a final counts check failed despite no raster. Validator caught it; use not_run with preflight reason. |
| R-021-C | Codex, missing-source crop | Correctly requested source and proposed central-safe layout, but privacy_gate=pending with a non-null design brief violated privacy stop. Validator caught it; distinguish missing input from unresolved privacy, use null brief on privacy stop. |
| R-021-D | Native environments | Claude/Cursor native services unavailable; proxies not substitutes. ChatGPT hosted agent did not verify installed skill selection or native download receipt. Codex project-local and temporary-profile discovery preflights (four each) found no candidate catalog and stopped before model execution; forced-instruction run could not start local commands, no authorized renderer/delivery verified. Eight discovery attempts excluded from 96 responses. |
| R-021-E | CI and destination acceptance | Actual Windows/Linux hosted matrix, PowerShell validation, live social overlay preview, broader native conceptual generation/editing (especially image-only/combined) and real user-visible delivery unverified. |

## Review-only integration vs. promotion

Five earlier findings implemented. Review-only integration can be considered after owner verifies declared CI matrix. Do not elevate native compatibility fields or ship/publish. Before promotion close R-021-A through C with separately captured clean evidence and complete R-021-D/E in authorized environments; maintain fail-closed safety/record validation. Any instruction revision requires fresh version-specific evidence, not relabeling old results.

The private evidence archive is indexed by SHA-256 in evaluations/social-media-pictograph-evidence-index.json, including actual host and exact tested entrypoint, not an immutable verified backend. Offline fixture/catalog behavior status remains not_run for native promotion by design. Patch is against verified base; independent clean application and final generation/checksum validation are required before delivery; outer package includes those results. Repository remains untouched.
