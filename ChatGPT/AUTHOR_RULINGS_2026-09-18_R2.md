# Author correction — extraction and terrain status

Execution update: fresh extraction has completed for all ten sheets; see
`FRESH_EXTRACTION_STATUS_2026-09-18.md`. Visual approval remains pending.

This ruling supersedes the earlier 2026-09-18 audit/delivery status and any
historical use of “approved”, “accepted”, or “approved v6” for Claude reliefs.

## Author instructions

1. Claude v6 reliefs are **unapproved**. Re-extract from source images before
   rebuilding terrain. Old arrays and their renders are historical evidence only.
2. Kethara's islands are present on the world composite. Include the corresponding
   world islands in registration; their omission is not an authorial ambiguity.
3. Ela Tarëm's `Review/Ela Tarëm hill extent.png` supplies the authoritative
   coastline, mountains and updated hills. Additional mountains must survive.
   Its native frame is 4914 x 8192, replacing the old 5248 x 8192 extraction frame.
4. Other displayed extractions look good. Retain the recorded interpretation
   rules while independently rerunning their extraction; do not reuse old masks
   or elevation fields as newly computed data.

## Consequences

- Invalidate old Ela Tarëm transforms, masks, hills, passes and elevations for new
  production. Re-register its authoritative sheet, not a warped old extraction.
- Correct Kethara's incomplete target component union from the world source;
  distinguish native detection from world placement in validation.
- Rebuild terrain only after showing fresh extraction fields. The master prompt
  requires visual sign-off before building on an extracted field.
- Fix LP's abrupt finalizer cap, transform-dependent latitude/scale, and erosion
  direction artifacts before a new terrain build. These are implementation
  defects, not questions asking the author to ratify historical output.
- Existing renders, datasets and failed attempts remain preserved. Their filenames
  may retain historical approval labels; this document revokes that status.

## Remaining decisions / dependencies

- No further ruling is needed on Kethara's presence or Ela Tarëm's source.
- Show corrected extraction and placement for visual review. If coast disagreement
  survives the corrected registration, present the actual remaining differences
  before selecting one coastline for the stitch.
- The author authorized installation. SciPy 1.18.1, opencv-python-headless
  5.0.0.93 and its NumPy 2.5.3 dependency are installed from PyPI under
  `ChatGPT/.python-packages`. Numerical smoke checks passed; see
  `physical_model/dependency_verification_20260918.json`. The bundled/system
  Python packages were not replaced. No remaining author decision blocks
  starting re-extraction; extraction and placement still require visual review
  before generating terrain.
- Hill ink overlaps the colors used in mountain shading. Ela Tarëm cannot use
  naive brown-pixel subtraction alone: new mountain shading would become false
  hills. Validate mountain/hill separation visually at native resolution.

No new topographic or habitability outcome has been validated by this correction.
