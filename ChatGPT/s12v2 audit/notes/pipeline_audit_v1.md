# S12v2 source, provenance, and selective recomputation audit

Recorded 2026-10-01. Scope: read-only audit of all eleven F67 candidates behind `Review/overlays and ai output/S12_rollout_v2`, their code, reports, provenance, archived tile inventory, and the current rulings. No shared producer, generation, canonical document, or running job was changed. This is a proposal/evidence note, not a new terrain candidate or author ruling.

The principal finding is that the expensive mountain evolution already exists in reusable form. Several visible discrepancies can be addressed at rendering, seam grading, plains/delta construction, or integrity stages. Changes to drainage directions or mountain morphology are more expensive and need bounded pilot evidence before acceptance.

## 1. Sources and audit trail

Reading order followed: current handoff `CEAROI_S12_HANDOFF_2026-09-26b.md`; root instructions supplied in chat; `prompts/CEAROI_MASTER_PROMPT_physical.md`; `ChatGPT/AGENTS.md`; current audit F63–F69; R107; current chain/driver/downstream producers; individual candidate provenance and reports.

Generated evidence:

- `../evidence/pipeline_metadata_v1.json`: verbatim small JSON reports and command/provenance pointers for eleven candidates, with provenance hashes. This preserves the information used for the conclusions below. No terrain arrays loaded.
- `../evidence/pipeline_compact_v1.json`: derived timing/gate/river tables, archived checkpoint file inventories, largest tile timings, hashes of the inspected code.
- `../code/pipeline_metadata_audit_v1.py` and `../code/pipeline_compact_summary_v1.py`: reproducible, read-only collectors. Both refuse output overwrite. The file-count glob in compact v1 includes retained `_part.npz` checkpoints; this is explicitly corrected in §4 below. It is an inventory, not a checksum or replay test of tile contents.

All project-relative source paths in this note are rooted at `C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding`. Let `RF` abbreviate `v3_new_world/modeling/intermediates/rf1` and `S` abbreviate `v3_new_world/modeling/scripts`.

Recorded production Python executable, from `v3_new_world/modeling/logs/refit_kethara_20260929_r1.log.provenance.json:289`: `C:/Users/Zakalwe/AppData/Local/Programs/Python/Python313/python.exe`. The collector used the bundled Codex Python; no package was installed. Access to the historical Python location was not verified here.

## 2. What the plates actually represent

The run is not uniformly driver v33. V32, v33, and v34 coexist intentionally. V33 adds inverse isotropic resampling and closes checkpoint handles; it is documented as bit-exact with v32 on unaffected sheets. V34 adds the Polnaria geometry adapter. Audit F65/F66 states the affine paths were proved bit-exact on tested windows. These facts do not mean every individual final array has been rechecked against all versions in this audit.

Source: `CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md:1520`, `:1560`, `:1613`; individual `RF/mountain_lem_<tag>_<slug>/report.json` and `PROVENANCE.json`, copied in the metadata evidence.

| Sheet | Candidate tag | Actual driver | Isotropic mode | Stage D gates | Recorded D minutes | Recorded downstream minutes |
|---|---|---|---|---:|---:|---:|
| Ela Tarëm | 20260929_r1 | v32 | fine | 9/9 | 3.51 | 15.70 |
| LP | 20260929_r1 | v32 | fine | 9/9 | 74.90 | 26.97 |
| Kethara | 20260929_r1 | v33 | fine | 9/9 | 467.98 | 17.13 |
| Karas Guran | 20260929_v1 | v32 | fine | 9/9 | 93.73 | 14.09 |
| Kal Ushar | 20260929_v1 | v32 | coarse | 9/9 | 75.08 | 11.11 |
| Arisca-Ulthwain | 20260929_r1 | v32 | fine | 8/9 | 48.07 | 16.59 |
| Sironia | 20260929_r1 | v33 | fine | 8/9 | 515.04 | 17.88 |
| Kal Torith | 20260929_r1 | v33 | fine | 8/9 | 700.27 | 15.39 |
| Polnaria | 20260929_v1 | v34 | fine/native | 8/9 | 62.94 | 16.10 |
| Alturasia | 20260929_v1 | v32 | fine | 7/9 | 164.15 | 18.24 |
| Maris | 20260929_v1 | v33 | coarse | 7/9 | 793.11 | 16.28 |

Important interpretation: D timings mix fresh evolution and resumed refits; ET's 3.51 minutes is evidence that its cache could be reused, not a forecast for rebuilding ET. Downstream totals are recorded successful seam/E/F/integrity/QA/plates/review/fjord-review calls, excluding review-site selection and hill-cap checks. They sum to 185.48 minutes serially. The existing sheet/review/fjord render calls alone sum to 8.66 minutes. New methods, higher-resolution products, and machine load can change these costs; neither sum is a promised runtime.

Ten sheets use C v20, seam v3, E v2, F v6, integrity v3. Polnaria uses their geometry-adapted versions C v21, seam v4, E v3, F v7, integrity v4. Individual C generation tags are often older than the final candidate: this is deliberate reuse, documented by `report.field`, not an omission. The latest chain v4 is the new-run default but did not retroactively rename prior jobs. Its title strings still refer to v32 and F v6 in places; executed commands and source hashes are the authority.

## 3. Findings ranked by confidence and likely return

### P01 — The diagnostic renders hide some existing detail, and use inconsistent elevation colour scales

**Direct code evidence.** `S/plates_sheet_build_v3.py:57` computes gradients with one scalar sheet-mean step for both axes; `:65` maps the tint using elevation / 6500; `:181`–`:183` decimates elevation with `[::f, ::f]` (typically f=8) and then computes overview shade. This is point sampling without an anti-alias filter, and shading after coarsening loses native ridge/valley shading. Meanwhile `S/plates_review_v1.py:36` uses separate local dy/dx and `:40` maps elevation / 3000. Its physical-proportions panel is resampled at crop-centre geometry (`:102`–`:108`). It improves aspect but is not a fully reprojected north-up frame or a correction for shear/latitude variation across a large crop.

**Consequence/inference.** An apparently smooth whole-sheet overview is not reliable evidence of absent fine topography. The same hill can appear greener/darker in one product and white/brown in another. Source reference posters have their own cartographic exaggeration, palette, and map scale. Direct visual judgement should first compare identical scale, colour transfer, light and local geometry. The existing physically matched ETOPO crops are stronger morphological evidence than poster colour similarity.

**Cheap improvement.** A new render-only producer should use a local metric/Jacobian for gradients, one declared elevation palette, a north-up/map-frame convention, explicit scale bars, and an anti-aliased overview. Render native-resolution relief before reducing the image, with an additional broad-relief layer only if explicitly labelled as cartographic treatment. Show single-light and multidirectional options, preserving a no-exaggeration diagnostic. A sharpened image does not count as newly resolved physical terrain. Physical arrays remain untouched.

### P02 — Karas Guran has one completed super river despite the explicit two-river ruling

**Direct evidence.** `AUTHOR_RULINGS_2026-09-25_R95_R97.md:84`–`:86` requires at least one on ET, two on KG, one on LP. Chain v3/v4 supplies `--super-rivers 1` to every sheet. `RF/heights_v17_20260929_v1_karas_guran/karas_guran_heights_v17.json`, `stage.super_rivers_R97.chosen`, contains exactly one completed record: mouth `[4095,1276]`, old L8 length 2684 km, traced valley length 410.9 km, six distributaries. The candidate list has other mouths. `S/l3_plains_stage_v6.py:843` stops when completed count reaches the requested number.

**Fix scope.** Change the sheet-specific count for KG to two in a new candidate chain/Stage F invocation, with an assertion that completed records meet the requirement. This requires F and downstream routing/integrity/QA/review, not Stage D. Whether a second candidate survives the current trace rules must be tested, not assumed. The recorded KG F call was 6.35 minutes; its complete downstream sequence was 14.09 minutes.

### P03 — Delta and super-river reporting are incomplete for assessing realism and connectivity

**Direct source evidence.** Generic deltas are constructed first from provisional pass-2 L8 discharge and receivers (`S/l3_plains_stage_v6.py:773`–`:785`). The super-river routine reroutes the modified surface once at `:837`, then chooses the highest-accumulation coastal cell within 30 native pixels of the old L8 mouth at `:851`–`:858`. The actual super delta is constructed around that snapped endpoint at `:974` and has its own 4–7 stochastic distributaries. `rec_s` retains the original candidate `mouth_yx` (`:848`); its update at `:1006` does not save the actual snapped mouth, centreline, branch paths, or a per-branch outlet result. `:1020` saves generic `drec` separately.

**Measured metadata facts.** Sironia has zero *generic* deltas but one completed super-river delta with six distributaries. The generic-delta counts therefore cannot be quoted as total delta complexes. ET/LP/Kethara/KG/AU super-record mouths lie at or within three native pixels of a generic delta; KU, KT and Alturasia's reported super mouths have no nearby generic delta (nearest 1214, 477, and 1910 pixels respectively). This separation is not itself an error: the super delta is separate and some lower-discharge mouths do not pass the generic threshold. Maris and Polnaria have no completed super-river records; no numerical requirement was identified for them.

**Physical limitations established by code.** Generic distributaries are bounded random walks with angular jitter, not a sediment-budget or avulsion simulation (`:403`–`:424`). Super distributaries are independently carved wandering branches inside a lobate fan (`:990`–`:1004`). They may encounter protected cells; the routine stops at water but does not report which branches actually arrive there. Water and shoreline remain fixed. Channel widths in completed super rivers are often 0.3–0.7 km, below a native cell on the larger sheets: this grid cannot resolve those widths or levees as physical landforms.

**Proposal.** Add actual endpoint/path records and branch survival checks on the final post-integrity surface first. For a medium-cost pilot, use a nested high-resolution lower-course/fan window with trunk discharge and boundary elevations inherited explicitly from the final coarse model. Compare channel slope, branch water reach, levee/interdistributary relief, connectivity and shoreline constraints, then render at equal physical scale. Preserve the coast unless the author specifically accepts a coastal extension. A particle/sediment/wave/tide model is an unrestricted option, not necessary to correct the reporting and count discrepancy.

### P04 — D8 direction bias remains measurable, especially on small-cell sheets

**Direct evidence.** `S/cearoi_erosion_v6.py:34` imports the v4 steepest-receiver kernel; `S/cearoi_erosion_v4.py:236` selects among the eight neighbours specified at `:56`–`:57`. Final QA grid-alignment indices (1 = the QA's uniform direction expectation) are ET 1.835, LP 2.046, Kethara 1.998, KG 2.043, KU 2.456, AU 1.918, Sironia 3.393, KT 3.056, Polnaria 2.727, Alturasia 2.296, Maris 4.418. These are final network-chord indices from `routing_qa.json`, not proofs that every visible ridge has this alignment or an unbiased Earth-normalized ratio.

**Related measured limitation.** Audit F65 (`CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md:1547` onward) reports Maris's 0.61–1.37 remaining aspect range under the one-factor-per-tile inverse resampling. V33 greatly reduced the original anisotropy; it did not make a large rotated sheet uniformly isotropic.

**Plan implication.** More erosion time alone is not a demonstrated solution. A medium plan can trial a local equal-distance grid with fixed buffer/outlets or a rotation-invariance pilot. Unrestricted options include a less directional receiver scheme, triangular/hexagonal mesh, or consistent metric resampling; they change drainage topology and must be validated on the same mountain, fjord, island and delta windows before any rollout. Do not add isotropic noise to conceal directional channels.

### P05 — Integrity can add long, one-cell incisions and still leave unresolved depressions

**Direct evidence.** `S/l3_drainage_integrity_v3.py:3` raises mountain cut limits to 800 m. Its inherited rationale at `:33`–`:36` keeps breaches one cell wide, describing a <=150 m gorge at 0.9–2.3 km resolution; this rationale is not automatically sufficient for an 800 m cut or the finer Maris/Sironia cells. Caps are defined at `:70`–`:72`; final JSON cut maxima reach 800 m on seven sheets. Audit F66 specifically records straight one-cell breach notches on Polnaria (`CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md:1595`).

**Recorded residuals.** Final unresolved depression shares of land: ET 0.3535%, LP 0.3287%, Kethara 0.391%, KG 0.217%, KU 1.17%, AU 0.515%, Sironia 0.196%, KT 1.051%, Polnaria 0.094%, Alturasia 1.725%, Maris 0.9888%. Exact unrounded source values are preserved in evidence. Some intermontane valleys have been accepted under R104-4; this is not permission to fill or erase every reported basin. D29's tie-sensitive fill/breach behaviour remains an open concern.

**Proposal.** Pilot the largest visibly artificial breaches using existing cut masks and their original surfaces: a physically sized, locally varying gorge cross-section with tributary joins, bounded by protections and non-increasing downstream grade. Add deterministic tie handling/local basin identity. Re-run whole-sheet integrity/QA after local edits, because window-edge outlets are not a global drainage proof. Do not smooth all cut pixels or widen every river uniformly.

### P06 — The sea-cliff limit and transition contract need endpoint-specific checks

R107-7 introduces the 1100 m sea-cliff maximum after the continent candidates were made. `RF/sea_cliff_check_20261001_v1/sea_cliff_check.json` reports above-limit coastal steps on nine sheets: Kethara 3577 cells, LP 5711, ET 3272, AU 1376, KG 640, KT 568, Alturasia 147, Maris 83, KU 49; Polnaria and Sironia zero. LP additionally has 389 fjord-side cells above 1100 m. The maximum sea-adjacent step is 3353 m on Kethara.

**Caution about the measurement.** This producer measures the elevation difference across a coastal land/water cell, often ~1–2 km across, not the height of a resolved vertical rock face. These are review flags, not instructions to clamp all coastal elevation to 1100 m. A high coastal mountain with a continuous steep slope may need a different interpretation from a vertical cliff. The original report itself was authorized as measure-and-record only.

The current seam producer already includes long water-facing-cliff patches (`S/l3_seam_grade_v3.py:1824`, `:1963`, `:2367`), with fjord water, channels, mountain stamps and fjord uplands excluded. The later author wording and any ongoing island/coast work must be reconciled before proposing overlapping changes. Interior range/margin fronts remain measured, not graded at `--apron-frac 0` (`:1811`, `:2178`), pending ADQ-137; the v3 chain explicitly records this deferral.

**Cheap-to-medium option.** Local coastal profiles + proposed terraced/back-cut slopes and seeded access valleys, protecting coastline and summit constraints, followed by integrity checks. Test a mixed island containing volcanic relief, plateau, plain and cliffs. Do not lower the whole island or erase the intended sharp 10% of interior joins.

### P07 — Source-class geometry is a separate issue from terrain detail

Polnaria's circle interiors/rings are diagnosed in F66/D34: class 11 margin labels generate raised shelves and linear rings, visible even in older v14. `S/l3_uplift_field_v21.py:428`–`:499` implements R91 margins and enclosed holes. A stronger erosion setting cannot reliably remove the wrong broad prior without harming nearby correctly shaped terrain.

Any fix requires the author to settle the class interpretation (ADQ-137/D34), a new local Stage C field, and the affected D tiles plus downstream stages. It belongs in the selective physical plan, not in a universal texture filter. Additional F66 concern: old-glaciated Polnaria ground receives p99 ~1995 m lowering in E, versus 625–1214 m on other sheets in final reports; it warrants a stage-by-stage visual crop, not an assumption that the deepest lowering is erroneous.

### P08 — Green Stage D gates are not whole-pipeline physical acceptance

F67 correctly labels Stage D gates. However all eleven Stage F reports have `record_protection_bitexact=false`; ET, AU, KT, Polnaria and Alturasia also have `land_above_sea=false`; Kethara additionally has `cliffs_bitexact=false`. The gate code compares against the earlier record (`S/l3_plains_stage_v6.py:1123`–`:1128`), including cells intentionally modified upstream by seam/glacial work. Thus a false value must be attributed to an authorized change or a defect by a spatial difference audit; it cannot be silently waived, and it does not alone establish accidental data loss. Report raw gate status, intended exceptions and residual failures separately.

`outlet_connected` comes from a routed/conditioned network (`:1129`), while integrity still reports unresolved physical basins. The final map's visible valleys and the hydrological routing surface are distinct claims. QA computes both precisely because they may differ.

### P09 — Ocean detail is outside these land diagnostic plates

The renders replace water with one flat RGB value (`S/plates_sheet_build_v3.py:73`–`:80`, `S/plates_review_v1.py:46`). F stages hold water/coastline; generic deltas do not build submarine lobes. Therefore a comparison with bathymetric posters cannot demonstrate a missing or inadequate ocean DEM from these plates alone. Marine relief, reef forms, coastal shelf and submarine delta fans need a separate bathymetry product/stage. R107-12 explicitly says reefs are realized as bathymetry in the marine stage. The final proposal must separate this downstream scope from remodelling the eleven continent interiors.

## 4. Selective-recompute mechanisms and hazards

1. **Post-growth fitting is already separated in code.** The tile assembly ends before the per-range fits (`S/l3_mountain_lem_v33.py:2324`). The raw model is saved as `<slug>_lem_raw.npy` at `:3896`, and final fitted D and its start are separately saved. Changes confined to envelope fitting/transition treatment can reuse evolution, provided the raw field and fit inputs remain valid. The signature is intentionally unchanged for some post-model flags, such as v24 pass ramps (`:3496` onward).
2. **Per-tile invalidation exists.** The base signature at `:2179` includes field path, global K/U/D/time, isotope mode and clocks. `sig_of` at `:2209`–`:2224` appends localized pass/region/fjord/small-cell/hill-headroom signatures only to affected tile bboxes; resume checks require the same bbox and signature at `:2230`–`:2238`. Changing a global parameter or field path invalidates all dependent tiles; merely renaming the field to a new generation can trigger full work. A new selective-local-field mechanism must hash the actual inputs per tile and prove unaffected outputs identical; never force an old signature onto altered inputs.
3. **Archives exist.** Complete tile names are present for all eleven candidates: ET 38, LP 179, Kethara 59, KG 47, KU 9, AU 57, Sironia 3, KT 34, Polnaria 46, Alturasia 43, Maris 8. Compact-v1 glob counts additionally include one retained `tile_*_part.npz` on Kethara, Polnaria and Maris. Candidate archive locations are in `pipeline_compact_v1.json`. This confirms filenames/size, not replayability; a pilot should open metadata and verify signatures first. Copy selected checkpoints to a new work directory. Never use the archive as `--work`.
4. **A small affected feature can live in a huge tile.** Recorded longest tile seconds: Kethara tile 2 27,649.6 (~7.68h), Sironia tile 0 30,436.9 (~8.45h), KT tile 7 41,637.1 (~11.57h), Maris tile 0 47,044.1 (~13.07h). Bboxes/ownership are in compact evidence. A claim that a 'local' change costs minutes is false unless it either stays post-growth or the group is safely separated with valid boundary conditions. Worker count does not accelerate one giant tile.
5. **Window output is not automatically production-equivalent.** F66 records `outlets empty` for a window entirely inside a resampled tile's domain. Integrity uses window edges as outlets. Use complete small group tiles where possible, or a halo containing real fixed outlet/held boundaries, score only the central region, and compare overlapping/expanded windows. A pass with arbitrary new edge drainage proves a possible local landscape, not an acceptable stitched result.

## 5. Three plans justified by this audit

### A. Minimal recompute: reveal the current model and correct late-stage omissions

- Standardize render scale/geometry/palette; create full-resolution native detail tiles plus anti-aliased overview and matched ETOPO controls.
- Add river/delta actual endpoint/vector records and post-integrity survival checks; remedy the KG super-river count in F only.
- Classify rather than ignore Stage F red gates, using saved before/after/protection masks; add end-to-end gate reporting.
- Keep existing physical D arrays. Inspect marine output separately; do not count flat blue diagnostic water as a terrain defect.

Expected benefit: better visual legibility, trustworthy comparisons, and a concrete specification repair. Physical improvement is limited to the affected plains/delta work. Cost anchor: 8.66 minutes for all existing-size render calls; 14.09 minutes for KG's recorded complete downstream path. These are anchors, not the cost of newly written code or 8k output.

### B. Medium recompute: selected physical repairs after four representative pilots

- Keep unaffected continents and D groups. Test localized natural gorge shaping of integrity breaches, varied delta/floodplain structure at finer local resolution, high-cliff transitions and complex-island boundaries.
- If an envelope fit or seam recipe is at fault, replay post-growth fits from raw/cached evolution; then rerun E/F/integrity/QA for the affected sheet. Where local equal-distance evolution or a changed Stage C prior is needed, rerun only demonstrably affected complete groups.
- Candidate pilot suite: LP/Kethara/KT fjord, Sironia mixed island or current Stage H mixed island, ET large mountain+canyon boundary, KG/ET lower river+delta. Include one deliberately difficult negative control, such as Maris's anisotropic tile or Polnaria's known circle prior.
- Accept only if matched-scale side-by-side physical terrain improves while authored mean/peak, island coverage, protected features, routes, coast, and raw-surface drainage remain within agreed bounds. Aesthetic improvement alone cannot erase those constraints.

Cost anchor: late stages 11–27 recorded minutes/sheet. A growth rerun can be many hours if it touches a giant tile (§4); choose the boundary/fit strategy before estimating. The bounded pilots must supply the real cost and improvement, not extrapolated pixel-count claims.

### C. Unrestricted recompute: only for changes that produce a material pilot win

- Introduce a physically consistent local-metric/multiresolution terrain representation, less directional flow topology, and terrain-family/age/lithology fields that create organized variation.
- Couple hillslope/channel erosion with depositional valley floors and delta/coastal processes; join marine shelf/reef/submarine fan models when their stage is authorized.
- Rebuild source-class errors only after the author rules on them, preserving authored heights, rough-country extents, plateau shares, cliffs and passed routes.
- Run the same pilots with convergence and rotation/grid-origin tests. Advance to a full recalculation only if gains remain visible at the user's final delivery scales. A globally finer raster or longer evolution is not itself a demonstrated gain.

Cost cannot be honestly specified before solver/resolution tests. Existing giant D tiles establish a multi-day risk for global recomputation; v33's Maris window tests already show that finer resampling can cost much more while making texture more parallel (F65). Consequently unrestricted is a contingency, not a recommendation to discard the current successful model.

## 6. Concrete pilot entry points, without launching production

Existing proven driver windows (origin y,x,height,width, from F65/F66):

- ET `[3850,3550,500,500]`: passes, lones and bound region; v34/v33 null check.
- KT `[3430,1907,500,500]`: hill headroom, small-cell case and G5 fjord detail; v34/v33 null check.
- Maris `[1700,4040,200,500]`: coarse/native/fine comparison; prior 600-step recorded times 103s coarse, 2237s native, 5662s fine. Use this as a geometry stress test, not a full-sheet prediction.
- KU `[1850,3800,400,400]`: coarse-mode null check.
- ET `[5017,3731,400,400]`: fine-mode null check.

Existing final-review crop centres (source: each `plates_review.../PROVENANCE.json`) include ET canyon plateau `[1535,2326]` size 460, its second canyon `[258,1813]` size 460, ET super-river old mouth `[1103,1145]` size 520, and islands `[1921,428]`, `[1098,4371]`, `[2451,1090]` size 360. Before using them as a pilot, inspect the plate and validate the *actual* final feature coverage; the review recipe is a locator, not a guarantee of representativeness.

Preserve for each experiment: immutable input generation/hash, crop and halo, scripts/hash/environment, exact parameters, raw proposed elevation delta, masks/paths, runtime/peak memory, same-render before/after, tests including null path and edge sensitivity, result/rejection reason, and limitation. No pilot result from this source-only subtask should be described as a tested physical improvement; the parent audit owns the experiments.

## 7. Reasoning log and corrections

1. Started from the user's 'v33 on all continents' description; individual provenance established the intentional mixed driver lineage.
2. Separated the nine D gates from late-stage physical/routing evidence; recorded Stage F false flags without assuming they prove loss, because gates compare older protections and intentional seam edits may explain them.
3. Identified render under-sampling and palette differences before proposing additional terrain noise: evidence of low visual detail must survive a corrected render.
4. Examined Stage F because delta/floodplain improvements can preserve costly D. Found hard-coded KG count mismatch and actual-mouth omission.
5. Corrected a tempting but invalid inference: generic delta count zero does not imply no delta, because super deltas are recorded separately. Attempted super candidates without `valley_length_km` were excluded from built counts.
6. Tested recompute plausibility against preserved tile bboxes/timings rather than affected-area fraction. Several 'local' edits would rerun a ~8–13h tile under existing grouping.
7. Corrected archive counts: broad glob includes `_part.npz`; all expected complete filenames are present. No checkpoint contents or numerical replay were verified here.
8. Interpreted R107 coast checks as whole-cell step flags. Did not propose a global 1100 m coastal height clamp.
9. Kept open author choices and R104 measure-only restrictions explicit. The user's current request authorizes audit and isolated proposals/tests, not replacing the final candidate arrays.
