# Social Media Pictograph v0.2.2: canonical candidate

The editable source is [SKILL.md](SKILL.md). Give the skill a picture, a description, or both, and optionally a platform and style. It creates an original visual and an appropriate text alternative, or a clearly marked design brief when rendering is unavailable. It is separate from caption-only and repository preview skills.

## Try it

- “Create a Facebook pictograph for our fictional workshop's reusable bottle initiative.”
- “Use the attached fictional diagram and make a square social graphic explaining it.”
- “Make an icon grid for 12 completed and 6 pending tasks, each icon representing 3 tasks.”

For exact integer data, the optional offline [helper](references/helper-contract.md) requires Python 3.10+ and Pillow 10.1+. Run from this folder:

```sh
python scripts/render_icon_grid.py --spec fixtures/exact-grid.json --output-dir /tmp/pictograph-review
python scripts/render_icon_grid.py --spec fixtures/story-grid.json --expected-size 1080 1920 --output-dir /tmp/pictograph-story
python scripts/inspect_raster.py /tmp/pictograph-story/pictograph.png --expected-size 1080 1920 --preview-dir /tmp/pictograph-story-preview
python -m unittest discover -s tests -v
```

Use a fresh output directory. The helper supports exact-count square, portrait and story layouts with generic circle/square/diamond marks and conservatively bounded optional Latin font support. It rejects duplicate JSON keys before writing. General conceptual and image-reference artwork requires an authorized capable host. Helpers report rendered-draft pending appropriate final review. The [response record](references/output-contract.md) has a machine-readable schema and an offline cross-field/artifact validator; explicit preflight and privacy states, no-input examples and local raster contrast sampling supplement actual accessibility/semantic review. The fixture and helper checks are synthetic, not host evaluations. Review [scenarios](fixtures/scenarios.json) with fresh disposable sessions before promoting a target.

## Candidate setup

The master is new and not migrated from a shipped skill. The repository generator produces review candidates for Claude and Codex (`SKILL.md`), ChatGPT and Cursor (`instructions.md`, with the canonical companion). For review, provide the entrypoint and its local resources in a disposable session or project. Verify actual host tool/file access before trying attachments, image generation or helper execution; pasting instructions does not install dependencies. For ChatGPT, an isolated custom GPT or instruction session may be used; for Cursor, use a disposable project or one-time instruction context. For Claude/Codex, use a skill-review session with access to the bundle. Do not replace existing configuration.

See [capabilities.json](capabilities.json), [ecosystems.json](ecosystems.json), [runtime operations](references/operations.json), [output contract](references/output-contract.md) and [visual accessibility guidance](references/visual-accessibility.md). The public-use privacy gate precedes generation. The 23 synthetic scenarios include actual badge, low-contrast and crop source fixtures; scenario definitions remain not_run, separate captured evaluations are evidence, not native acceptance. No installation, publication, promotion or platform compatibility is claimed.
