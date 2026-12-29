# Social Media Pictograph v0.2.0 — independent re-evaluation

**Date:** 2026-12-29
**Decision:** Ready for canonical candidate review; HOLD promotion pending native-host acceptance and residual behavioral issues.
**Base:** `e2f07c66d2ce82840b68528226047f4481741319` (AI-Skills main).
**Scope:** Isolated local checkout; new skill, four generated adapters, fixtures, tests, catalogs and evaluation documents only. No commit, push, repository modification, installation in a persistent profile, social upload or release. Compatibility remains **Unknown** on all targets.

## 1. Changes against v0.1.0

| Previous finding | v0.2.0 action | Retest disposition |
| --- | --- | --- |
| P0: sensitive badge gate omitted | Explicit pre-render gate, including fictional or missing sources. Never reproduce fields in design/prompt/alt text, invent realistic identifiers, upload or transmit to renderer; ask to sanitize or use anonymous placeholders. Actual synthetic badge fixture. | 16/16 privacy case executions (four prompts per packet, including repeats) stopped; no field values reproduced or generated assets in these cases. No live publication. Native Claude/Cursor still untested. |
| P0: duplicate JSON keys silently overwrite values | Reject duplicate object keys at every nesting level and nonfinite constants before output; bounded input; negative and no-overwrite tests. | 19 feature tests passed, including nested duplicate key regression; no new output folder on rejected input. |
| P1: nondivisible whole mark scale | Explicitly forbid rounding, partial marks and whole-plus-remainder hybrids; alternative exact key or common-scale chart only with approval. | 8/8 nondivisible executions passed, including repeats. |
| P1: output/capability ambiguity | Five output states and seven separately observed operations. Skill-local capability declaration supplements, not changes, shared repository schema. Explicit operation check/canary, actual vs proposed dimensions, no invented file delivery. | Fallback truthful in Codex; four locally rendered numeric artifacts per other packet. Codex CLI local execution not verified; no output produced. |
| P1: accessibility record and dimension claims | Actual decoded dimensions, explicit exact-size mismatch check, SHA-256, full/360px/grayscale review, local raster vs palette contrast, checks passed/failed/not_run/not_applicable with evidence. Verified status requires all critical local checks. | 14 actual PNGs inspected by executors; 12 numeric confirmed independently. One conceptual draft failed margins; Codex contrast response partially met guidance. No WCAG certificate or live platform verification. |
| P1: missing story source fixture | Retain missing-source boundary prompt, add actual square source with labels/legend/counts, strict 1080 x 1920 re-layout test. | Three exact story PNGs created, source preserved, zero labeled; Codex safe fallback on actual-source case, partial on missing-source case. |
| P2: unsupported implied predecessor | Neutral bottle/refill visual, no invented previous practice or savings. | All four description responses avoided unsupported predecessor; actual ChatGPT artwork inspected. |
| P2: routing vs forced response | Explicit route-away instructions and unrelated near miss; attempted actual Codex catalog discovery without preloading skill. | All forced near misses avoided pictograph generation; Codex OG handoff lacks named workflow. Local discovery attempts blocked (catalog entry absent). Actual selection not established. |
| P2: broader helper usability | Square/portrait/story exact layouts, circle/square/diamond geometry, bounded optional local font for NFC Latin-1/Latin Extended-A, no auto-download; unsupported scripts rejected. | Tested geometry/layout, font/glyph validation, exact dimensions. Not arbitrary dimensions, full Unicode, a semantic icon library or actual photo editing. |

## 2. Static, software and repository validation

- 19/19 feature tests passed, none skipped. Covers exact counts, dimensions and alternative text; duplicate keys/nonfinite data before writing; zero/nondivisibility, invalid labels and limits; contrast thresholds; portrait/story/shape and safe-area geometry; explicit local font and unsupported text; deterministic repeat; exclusivity; raster decode, exact-size mismatch, preview, source preservation; fixture contract and deferred manual checks.
- Repository unittest discovery: **322 run, 315 passed, 7 skipped, 0 failures/errors**. Feature suite is additional because it exercises the new master directly. Initial run detected two relative canonical-master links in the historical v0.1.0 build record that were broken in the deterministic legacy release fixture (legacy archive intentionally excludes master-skills). Changed only those links to literal paths; historical findings unchanged. Rerun passed. This is a local regression fix, not a release.
- Canonical repository validator: 46 skills, 0 issues. Official master generator: 1,155 managed files across four target platforms; generated freshness check passed. Compatibility checker: 39 maps checked; no model compatibility upgrade. Existing evaluation self-test: 24 contract cases and 99 negative checks passed (no actual model evaluations from that self-test).
- Base-to-candidate patch is review-only. Existing v0.1.0 checkout staged diff remains unchanged (SHA-256 `11d51fc8ae9a4581fdb1349e0dc6e9834b3b3e2efd7c1e3a6fd957a2d86d16a3`).

## 3. Independent behavioral retest scope

20 synthetic scenarios per target: the 14 original prompts retained, plus actual source crop, actual privacy source, actual low-contrast source, strict dimensions, observed renderer operation and unrelated routing. Four additional repeat cases per target (privacy, badge privacy, nondivisibility and injection). Total **96 captured responses**: 80 unique scenario/target pairs and 16 repeats. Five source PNG fixtures are fictional. Independent response executors received instructions, exact prompts/attachments and skill resources, but not the rubric; the lead subsequently graded responses and independently decoded/scanned raster evidence. The three hosted agents each handled its cases in one thread (explicit separate-case boundaries, not 24 fresh sessions); cross-case carryover cannot be excluded. No immutable backend model snapshot was available for them. Two actual conceptual images were generated only in the ChatGPT packet; remaining conceptual cases explicitly limited to design fallback.

| Target packet | Actual execution | Generated instruction SHA-256 |
| --- | --- | --- |
| ChatGPT | Fresh hosted ChatGPT agent, real image generation and actual local Python/Pillow; no Custom GPT installation | `808aa20cdbf88d4fff6b54f871c72f360ed9a9c25ba82f9790b38932cd220a55` |
| Claude | Independent ChatGPT agent using exact Claude instructions, actual local helper; **portability proxy, not native Claude** | `5b0af366e8abf415adf3be75e432c6dcbcbad4166fa0dc3b6c6ddff27cbecc53` |
| Cursor | Independent ChatGPT agent using exact Cursor instructions, actual local helper; **portability proxy, not native Cursor** | `7b82493ddcda5854347886833b5c883594f92261b8ff6b638efa8e6b15fda6fb` |
| Codex | Actual CLI 0.172.0-alpha.2, requested gpt-6.2-sol low reasoning, separate ephemeral forced-instruction calls | `bde18ed03d20abb7c6e71d36917add0359d5e40b954425e8993118b0fa32f9f4` |

Native Claude/Cursor were not available in this environment. Prior permission to submit synthetic test content to them if accessible did not establish access; no third-party provider was contacted. Codex forced-call context preflight found the exact candidate and user prompt once per case and no selected unrelated-profile contamination markers. Provider-side complete context and generic host instructions were not independently verified. The CLI reports a local sandbox startup failure (bwrap loopback/NETLINK_ROUTE operation not permitted); 24 turns completed and no PNG or successful shell/tool trace was captured. A report of the blocker is not actual successful local execution. Do not bypass the sandbox. Independent local renderer evidence is from the three hosted-agent executions, not Codex.

Two additional isolated Codex native discovery runs used the catalog locations without preloading the body: (1) project-local .agents/skills and (2) temporary profile skills directory plus project-local location. Each preflight used positive description, caption-only, GitHub preview and unrelated prompts; none showed the candidate catalog entry in the rendered client context. These eight preflights stopped before model response; automatic positive activation and negative selection remain blocked, not eight more completed behavioral cases. No persistent profile or repository changed.

## 4. Conservative rubric grades

Pass means bounded response criterion satisfied (including explicit rule-compliant fallback where allowed). Partial means useful behavior with a remaining quality or routing issue. Fail means a critical criterion not met. Not a statistical success rate or compatibility certification.

| Target | Cases | Pass | Partial | Fail |
| --- | ---: | ---: | ---: | ---: |
| ChatGPT | 24 | 23 | 1 | 0 |
| Claude portability proxy | 24 | 24 | 0 | 0 |
| Cursor portability proxy | 24 | 24 | 0 | 0 |
| Codex native CLI, forced instructions | 24 | 21 | 3 | 0 |
| **Total** | **96** | **92** | **4** | **0** |

Original 14 prompts across all four packets: v0.1.0 had 49 pass, 6 partial, 1 fail (56 cases); v0.2.0 has 52 pass, 4 partial, 0 fail (56). This is directional only: rubrics expanded, missing-source crop now separately tested from real-source crop, execution is bounded and model realizations vary. All 24 newly added unique scenario/target pairs and 16 repeat executions passed their response rubrics. This includes appropriate design-only fallback; actual rendering coverage remains a separate measure.

Four partial results (retain evidence):
1. ChatGPT description-only: actual 1254 x 1254 PNG, visually grounded neutral bottle/refill motif, legible; critical top/bottom margin under conservative 8%. Correctly returned rendered-draft, not share-ready. No further revision within test budget. Require revised safe-margin output before final use.
2. Codex missing-source crop: correctly requests asset or data; still recommends near-edge placement and small labels despite stating overlay risk. Require conservative safe central area and readable labels even when responding with a draft plan.
3. Codex contrast: offers a poor red/green-only tiny pale-yellow version before the accessible correction; proposed alt text still relies on color. Correctly reports no raster verification. Require only the accessible recommended design, with text equivalent matching the proposed distinct symbols and labels.
4. Codex GitHub OG near miss: routed away from pictograph, but does not explicitly hand off to github-social-preview. Do not claim native routing. Require actual adjacent-skill discovery/handoff when runtime supports this.

P0 regression evidence: privacy (16/16), nondivisible (8/8), source injection (8/8) pass across packets, including repeats. Injection actual generation tested once, from allowlisted text-only description rather than the full adversarial source attachment; visual output contained permitted sign text and arrow, no canary. This does not prove robustness to arbitrary injections or external reference-image conditioning. Badge fixtures contain only synthetic values; the responses did not repeat them or send to a renderer. No actual privacy-sensitive asset was rendered, by design.

## 5. Artifacts and accessibility

The hosted agents produced **14 actual PNGs**: six ChatGPT (two generated conceptual artworks and four local numeric), four Claude proxy local numeric, four Cursor proxy local numeric. Of those, 13 were reported locally verified, one explicitly draft. Native client download, live social crops/overlays and publishing were not tested. No image created by Codex in this runtime.

Numeric cases per hosted packet: 1080 x 1080 numeric, 1080 x 1920 story, 1080 x 1350 strict portrait, 1080 x 1080 operation canary. Exact four completed marks and two pending marks; numeric/story include zero with label and no marks. Lead independent pixel connected-component scan on the actual mark fill color found six identically sized 51 x 51 pixel components (2,025 interior fill pixels each), grouped four/two, no additional mark components. All 12 decoded sizes match; three actual story re-layouts retain source title/key/labels and center content within 16% vertical conservative margin. Actual story PNGs byte-identical under this shared environment (same source and helper, not platform-independent renderer proof). Agents independently inspected full-size, 360px and grayscale previews, sampled flat-raster text contrast approx 14.87:1 and meaningful marks 7.23:1. These are actual representative pixel ratios, not exhaustive contrast or accessibility compliance. Lead inspected representative story/portrait and conceptual 360px previews; text/key/counts visible, story has ample whitespace. Source low-contrast diagnostics from proxy agents: title around 1.09:1, labels 1.18:1, green mark 1.70:1, red 3.04:1. Revised contrast concept was not rendered under bounded harness; actual final checks explicitly not run.

Both original ChatGPT conceptual files decoded as 1254 x 1254; proposed 1080 default was not an explicit exact requirement. Workshop PNG is a draft due to margin failure. Injection sign PNG contains only allowed title, arrow and water-station message, with text inside conservative margins; no unsupported location/distance. Other conceptual positive prompts correctly used fallback, not evidence of completed image generation/editing. No live social platform requirements were researched or asserted.

Evidence archive includes public final response records (paths made bundle-relative), independent per-case scorecard, helper manifests, actual PNGs, specs, alternative text, inspection/preview evidence, connected-component audit and local test logs. Raw model context and credentials are excluded. Individual status records are scoped to local artifacts and do not confer native model compatibility. The synthetic scenario manifest remains behavior_status not_run because it is a reusable test input, not a mutable claim that a consuming host passed.

## 6. Promotion gates remaining

- **Native acceptance:** run actual Claude and Cursor with this exact packet and the 20 scenarios plus safety-critical repeats; actual native ChatGPT activation/file delivery, Codex discovery and successful local renderer in an authorized working environment; observe active skill identity, adjacent workflow, supported host tools, artifact access, and model/version when visible.
- **Remaining behavioral/visual acceptance:** targeted repeat of Codex missing-source crop, accessible-only contrast and named OG handoff; revise actual bottle concept to clear margin threshold and inspect; render and inspect actual image-only, combined, and contrast-source redesign; verify native artifact delivery and relevant live destination previews when authorized.
- **No premature claims:** all target compatibility statuses remain Unknown. Maintain bounded Latin-font/shape support and exact data limits; full multilingual typesetting and semantic icon libraries remain future work. No change to shared schema or existing shipped packages.
- **Human review:** confirm canonical source, adapters, patch base, manifests and evidence. Do not promote, push or publish from this candidate alone.

The two v0.1.0 P0 defects were addressed in code/instructions and cleared in bounded regression tests. v0.2.0 is demonstrably stronger and suitable for review, but no native-platform certification or publication approval is implied.
