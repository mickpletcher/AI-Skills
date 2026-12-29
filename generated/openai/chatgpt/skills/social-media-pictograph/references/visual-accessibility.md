# Visual and accessibility review

## Communication and composition

- Use a single primary message, recognizable icons or original visuals and a strong hierarchy. Use generous whitespace; keep critical content at least 8% of canvas width/height from edges as a conservative draft margin. Verify placement-specific overlays separately.
- Prefer a short title and a few meaningful labeled elements. For long information, offer a carousel or full text equivalent rather than squeezing fine print into one image.
- The conceptual mode communicates an idea, not numerical scale. Avoid pairs/countable groups that could imply unprovided statistics. Use an exact icon grid only for grounded values. Use uniform symbol shape and area, legible row labels and a visible “1 icon = N units” key; mark missing values as unknown, not zero. Do not substitute icon sizes for counts.
- Distinguish visual interpretations from evidence. If a generated image could be mistaken for an actual scene, label it illustrative when context requires.

## Before delivery

1. Decode the saved image if file access is available; inspect actual dimensions and format. Confirm it opens; check for unintended cropping, clipped text, artifacts, wrong spelling, inconsistent icons or extra text. Reinspect every placement variant.
2. Inspect the finished composition at its full size and about 360 px wide (or the destination's actual preview, if authorized). Can the main text and labels be read without zooming? If not, simplify or enlarge. Check letter spacing and adequate separation.
3. Check contrast of foreground against its actual local background. For sRGB flat colors use the WCAG relative luminance calculation with ratio (lighter + 0.05)/(darker + 0.05). Require at least 4.5:1 for all text (conservative even for large type) and 3:1 for each meaningful mark versus its immediate background. For robust rendering request near-black/white or equivalent solid high-contrast pairs and target at least 4.5:1 for meaningful marks in the design. A nested mark (for example a droplet on a bottle) must pass against the bottle fill, not just the page background. Use the lowest measured relevant sample; do not average. If any critical text, mark, legibility or margin check fails, simplify/revise once when authorized and recheck all checks on the replacement, otherwise retain draft. For photos/gradients use a solid panel if contrast varies. A palette-level calculation is not proof that the final raster passes.
4. Check the meaning in grayscale or without color: distinct text labels, icons or patterns—not red/green alone. Check natural reading order, particularly for multicolumn layouts. Do not put essential information only in icons.
5. Write brief, useful alt text based on the final visible graphic rather than the intended prompt. Include the main message and important visible text; if there are quantities, include their values, labels and units. Avoid redundant “image of,” keywords or unobserved details. If the graphic is dense, add a complete text equivalent/caption with all relevant values, legend, units, qualifiers and source. Do not assume the alt text was embedded in a file or set on a social platform.
6. If an actual visual check cannot run, mark it not run; a rendered image with failed critical checks is a draft, not share-ready. Do not claim WCAG compliance or assistive-technology certification from these checks.

For accessible source guidance, see [W3C image tutorials](https://www.w3.org/WAI/tutorials/images/) and [WCAG contrast minimum](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html). These are reference pointers, not a compliance claim.

## Final review evidence

Use the [output contract](output-contract.md) to record each check as passed, failed, not_run, or not_applicable, with observations. A measured flat palette is not exhaustive actual raster contrast, especially over image backgrounds and antialiased edges. For sampled raster values describe sampling and limitations, use solid panels where contrast varies, and do not claim compliance. Treat exact requested dimensions separately from draft placement defaults. For story layouts reserve additional top/bottom space (the local helper uses 16% as a conservative draft); independently verify actual destination overlays if available, never infer them from these margins. Re-layout from actual supplied data/asset, then revalidate the new composition and text alternative.

For photos and screenshots, apply the public privacy gate before any renderer sees the source. An original image containing an unrelated directive can condition a generative model even if text instructions say to ignore it; extract only approved content, or use an authorized sanitized copy with the irrelevant strip removed. Review final image and text for leakage, including sensitive data in alt text, not just the visible artwork.
