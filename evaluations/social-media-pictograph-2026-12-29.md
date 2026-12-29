# Social Media Pictograph: bounded candidate evaluation

Date: 2026-12-29. Base: `e2f07c66d2ce82840b68528226047f4481741319` (main of [AI-Skills](https://github.com/mickpletcher/AI-Skills)). New independent master: `master-skills/social-media-pictograph/SKILL.md`. No migrated source, existing shipped skill, release package, named model profile, repository settings, or external account changed.

## Existing-work check

The default-branch canonical catalog, default-branch code search for pictograph, issue and commit search, and all three other visible branch catalogs (docs/community-standards-20261104, feat/room-privacy-inspector, fix/n8n-embedded-json-coverage) returned no pictograph candidate. A clean shallow main checkout confirmed no tracked path containing pictograph or infographic and no tracked pictograph/pictogram text. This is a bounded search, not a guarantee about private, unindexed or deleted work. Related skills remain distinct: caption-only writing, blog-to-social and GitHub repository social previews.

## Scope

- Input modes: inspectable image, written description/current visible post, or combined inputs. Explicit missing-image, conflict, source-injection, and missing-rendering fallbacks.
- Output: original conceptual pictograph or grounded quantitative pictogram, platform-aware composition, image file when actually rendered, and alt text/text equivalent. Native image generation/editing is conditional; design-only output must be labeled. Social posting, upload and scheduling are excluded.
- Candidate placements: Claude, ChatGPT, Cursor and Codex. Four host adapters and repository-standard capability/ecosystem declarations. The current model capability vocabulary has image_understanding but no image_generation key: native generating/editing is explicitly documented as an independent runtime condition, without modifying the global schema.
- The optional offline exact-count helper requires Python 3.10+ and Pillow 10.1+. It renders only 1080 x 1080 generic-circle grids, at most four groups and 12 circles per group, using printable ASCII labels; it is not a general visual generator or photo editor. Zero has a visible label and no circles. Nondivisible, overlarge and low-contrast inputs fail rather than rounding or hiding data.
- Placement dimensions are design defaults (square, portrait, landscape, story), not verified current upload limits. Each crop requires a fresh visual review.

## Synthetic fixtures and accessibility

The scenario manifest (`master-skills/social-media-pictograph/fixtures/scenarios.json`) contains 14 fictional behavior cases including description-only, image-only, combined, numeric, missing attachment, conflict, prompt injection, unavailable tools, privacy, contrast, crop and near-miss routes. Two actual synthetic 720 x 480 PNG signs were created locally, one with an inert injection canary. No personal photos or live social content were used. These cases remain behaviorally **not run**; the local tests validate fixture structure and actual image decoding, not LLM performance.

The ten deterministic helper tests cover correct 4/2/0 counts for 12/6/0 tasks at 3 tasks/circle, dimensions/format, text alternative, rerun equality in this environment, contrast calculation/rejection, invalid values, unit/label constraints, dense boundaries, no overwrite and fixtures. The tool reports visual and semantic review as not_run because those are not automated measurements.

The sample PNG was actually rendered and visually inspected at 1080 x 1080 and 360 x 360. The title, legend, three labels and circles were legible, unclipped and consistent with the text alternative; values and identical circle color make the message independent of hue. Flat palette contrast: text/background 14.87:1, mark/background 7.23:1. Sample decoded dimensions 1080 x 1080; 40,040 bytes; SHA-256 `0c67b7aad71647314e687cd6e8e8c126f06ddf404bb73c6021c2e19150b8baf3`. The sample is a deliberately plain exact-count graphic, not a demonstration of native artistic image generation. No WCAG certification, actual social preview, screen-reader test or accessibility audit of a host is claimed.

## Local repository validation

Python 3.12.16, PyYAML 6.0.3, Pillow 13.0.0 on Linux. Official repository tools were run against a complete local shallow checkout of main. All four generated bundles were produced through the actual generator, followed by the compatibility-map refresh and second generation. No generator, capability schema, or profile changes were needed.

The first full regression run caught one error: the new Cursor adapter was copied to the wrong path in the local assembly. The adapter was moved to the correct skill directory, the official generation sequence was rerun and the focused integration check was repeated. Initial failure is retained here; final results follow.

| Check | Result |
| --- | --- |
| `python tools/generate_master_skills.py --check` | Passed; 39 canonical masters, 108 placements, 1,123 managed files in the complete checkout |
| `python tools/skill_compatibility.py --check` | Passed; all 39 maps current; new host compatibility Unknown |
| `python tools/skill_repository.py validate` | Passed; 46 shipped skills, 0 issues |
| `python -m unittest discover -s tools/tests -v` | Passed; 322 tests, 7 environment-dependent skips, 315 passed |
| `python tools/evaluate.py self-test` | Passed; 24 existing synthetic cases and 99 negative checks; no model calls |
| `python -m unittest discover -s master-skills/social-media-pictograph/tests -v` | Passed; 10 helper tests |
| New repository integration checks | Passed; 3 tests, including optional helper suite (Pillow available) |

The existing candidate inventory grows from 38 to 39 masters and 104 to 108 placements. New generated files and global candidate manifests are additive apart from updated inventory totals and the target-decisions hash; no shipped files or other skills' generated files were altered.

## Remaining acceptance gates

Run fresh disposable sessions on each intended host/model with the synthetic cases, recording exact model/host, skill revision, activation/routing, file access, image tool observations, output captures, manual rubric grades, accessibility inspection and limitations. Distinguish a fallback pass from genuine rendering. Check actual image input fidelity, generated lettering, native rendering/attachment delivery, and platform previews independently. Verify current platform specs only when needed. No behavioral promotion, native-host acceptance, publication, installation, package build, or merge is authorized. The structural candidate is ready for human review, not production endorsement.
