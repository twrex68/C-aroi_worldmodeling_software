# ChatGPT work on Cëaroi

**Latest correction:** [Marked contacts are confirmed inner foothills](AUTHOR_RULINGS_2026-09-18_R4.md).
[R4 results and current data paths](INNER_FOOTHILL_STATUS_2026-09-18_R4.md).
The R4 resolved fields and maps are under `physical_model/outputs/inner_foothills_v4_20260918_01/`.
The former grey contact marks are no longer ambiguous.

**Current extraction results:** [All ten hill-art sheets, R3](HILL_ART_STATUS_2026-09-18_R3.md).

**Latest author rules:** [All-continent hill art and terrain semantics](AUTHOR_RULINGS_2026-09-18_R3.md).
The nine-base/one-hill extraction below is superseded as a production source set.

**Latest results:** [Fresh extraction and review](FRESH_EXTRACTION_STATUS_2026-09-18.md).
All ten source sheets have now been re-extracted; new feature maps await visual
sign-off. The older terrain renders remain unapproved.

**Current authority:** [Author corrections](AUTHOR_RULINGS_2026-09-18_R2.md).
Claude v6 terrain and the existing topographic renders are **unapproved historical
outputs**. Fresh extraction is required; Ela Tarëm uses its hill-art sheet for
mountains as well as hills. Older approval wording below is superseded.

This folder holds ChatGPT-authored code, derivations, reviews, and generated
outputs for this project. Shared source maps, canon and approved model inputs
remain in their existing locations. Follow the root AGENTS.md and the physical
model master prompt.

## Registration review

The current delivery index is `PHYSICAL_MODEL_STATUS_2026-09-18.md`: ten native
topography maps, verified numeric-data references, extraction reviews, bounded
registration proposals, and the outstanding questions before stitching.

`physical_model/scripts/c1_registration_review_v1.py` replaces the seam-survey
logic for ChatGPT work. It reads the existing RF1 masks and approved component
unions without changing them. It saves an explicit baseline transform, compares
land with and without freshwater exclusions at that SAME placement, and measures
bidirectional coastline separation on Cëaroi's sphere.

Requires Python, NumPy and Pillow (available in the bundled runtime). SciPy is
optional: its KD-tree accelerates distances; a bounded-memory exact NumPy fallback
is included. No OpenCV dependency or package installation is required.

From this folder, using a Python executable with those packages:

```powershell
python physical_model/scripts/c1_registration_review_v1.py --slug kethara
python -m unittest discover -s physical_model/tests -v
```

Outputs go to a new timestamped directory under `physical_model/outputs/`.
Optional `--candidate-transform PATH` evaluates a reviewed/proposed transform JSON
against the baseline. It does not optimize or adopt a transform. `--output-dir`
must name a directory that does not already exist, preventing overwritten results.

See `physical_model/derivations/01_registration_review.md` for definitions and
limitations. The next modeling step remains a proposed Kethara registration refit,
then visual review before stitching. The user selected registration investigation
on 2026-09-18; no coastline-precedence ruling has yet been made for residual seams.
