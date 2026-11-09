# LP producer-version reconciliation, 8 November 2026

This resolves the open reconciliation item in the 8 November producer-version status note: manifest v1 pins uplift v34 and mountain driver v63, while uplift v35 and mountain driver v64 exist in the preserved bed/fit-floor repair lineage. The resolution below is read entirely from approval and provenance records, never from version suffixes, and discards no accepted correction. It changes no code, no manifest bytes and no approvals; it specifies what manifest v2 and runner v60 must carry.

## The accepted carving line, from the records

1. **Bed-completion field: `l3_uplift_field_v35` (sha256 `af56776427f9f5eae4ba7d0a78b3619f0d266ec2161458d26f65c50d7bbd14cd`).** Run `20261029T104927_l3_uplift_field_v35_adf244` produced `rf1/uplift_field_20261029_bed_completion_c35_lp` with `--stamp-bed-completion`, authority "R151; 2026-10-29 points exhausted proceed", requested by the author via the integrator, exit 0 (its PROVENANCE.json). R151 carries the author's verbatim physical rule: "yes that was the rule, the original cores and ridges rise with raised beds and then are carved by erosion/glaciation/etc." The v35 header records that it extends v34's native selector with the opt-in missing-bed lift; v34 (sha256 `f88bb1d9…adcf2`) is its exact parent, not a competing candidate.
2. **Selected carving: `l3_mountain_lem_v63` (sha256 `e17a634a…f22c`, the manifest v1 pin).** Run `20261030T160004_l3_mountain_lem_v63_137e19` produced `rf1/mountain_lem_20261030_lone225_carve_v63_lp` with `--field …bed_completion_c35_lp`, authority "R151; bed-derivative review". The author instructed: "Proceed with that recommendation: keep the improved carving, fix the fitting-created drainage blockage…" (LP_LONE225_CARVE_REVIEW_RESULT_2026-10-30.md).
3. **Accepted local drainage repair: `l3_drainage_integrity_v7` local branch.** The repaired carving/outlet plate was accepted for continuation: "Looks good, proceed with the remaining downstream stages and hydrology checks, keeping the improved carving…". The selected terrain is `rf1/drainage_integrity_20261030_lone225_local_v7_lp/lp_elev_integrity.npy`, sha256 `cfae6f438fc2205a4bf3cea35632a38fd579846a574f50bfea88464f544b46b1`. (The ETOPO-comparison guidance in that acceptance was later superseded by the 31 October fine-GIS source revision; the carving acceptance stands.)
4. **Approved fit-floor correction: `l3_mountain_lem_v64` (sha256 `2ffa7a3e7bcb3a9f41589ed5222ba42d5d46f949a9295cd19860aa1288d5bf25`).** The committed contract `evidence/LP_R04_20261025/downstream_fit_floor_20261030_r5.contract.json` records authority "Author approved existing fit-floor repair and 750 total path events, 30 October; R151", runs `l3_mountain_lem_v64.py --repair-fit-floor` on exactly the v63 carve and the v35 field (456 repair cells, maximum raise 20.849 m), freezes both v63 and v64, takes the accepted v7 surface as `--input-heights`, and certifies `driver_default_functions_exact: true` (v64's default path matches v63). Its scope is downstream-review-only: the fit-floor repair is approved; the chain's outputs are not final terrain acceptance.

The 31 October detail pilot that followed this chain failed its morphology review and was rejected by the author; that rejection binds the plains-detail result, not the carving line above, which every subsequent record calls preserved and accepted.

## Resolution for manifest v2 (decided from the records above)

- **uplift stage: pin `l3_uplift_field_v35`.** The accepted carving consumed the v35 bed-completion field under R151. Manifest v1's v34 pin predates the bed-repair lineage; v34 remains recorded as v35's exact parent and stays in the code inventory. Pinning v34 would silently discard the author-accepted bed completion.
- **mountain_carve stage: keep `l3_mountain_lem_v63`.** It is the producer of the selected carving. v64 does not replace it as the carve candidate.
- **new fit_floor stage between mountain_carve and seams: pin `l3_mountain_lem_v64` with `--repair-fit-floor`,** citing the r5 contract as its approval and qualification record. This carries the approved floor correction without promoting v64 by suffix; the committed contract, not this document, is the authority.
- **accepted-lineage preservation block:** manifest v2 records the four generations above (field, carve, v7 local-repair surface, fit-floor output) as immutable accepted evidence with their hashes, distinct from integration candidates. The drainage stage's integration candidate (integrity v14) is unchanged by this; the v7 local repair is a completed accepted artifact, not a stage to re-run.
- All current on-disk identities were re-verified today: v34, v35, v63 and v64 each match their recorded approval/provenance hashes, and all four files are tracked in Git. A new regression (`tests/test_version_reconciliation.py`) pins v35/v63/v64 to the recorded hashes and v64 to the committed contract's frozen entry, so a silent edit of a reconciled producer fails CI.

No ambiguity requiring an author ruling was found: every selection above is carried by a recorded author instruction or an author-approved contract. What this resolution does NOT do: accept terrain, qualify banks, adopt newer seam/glacial/plains versions (they remain integration candidates per the manifest), or approve the pending allowance.

## Runner v60 / manifest v2 specification

Phase 2 of [the alignment review](LP_ALIGNMENT_REVIEW_2026-11-07.md) remains the governing frame (one new runner version; v59 stays byte-identical as the record). This reconciliation adds its version content. Runner v60 must:

1. Bind each manifest candidate per stage behind an explicit flag with a bit-exact null path to v59, proven per swap on windows: seam v15, glacial v12, plains v126, interiors v14, integrity v14, and now **uplift v35 and the v64 fit_floor stage**.
2. Add the two missing post-stages (comparison = dem_anchors v8; gis_export = pilot v3).
3. Read `land_spacing_m` and the hold wording from the manifest, retiring v59's hard-coded "250 m" text.
4. Keep the EARTH_WORKFLOW_HOLD; nothing in this specification weakens it.

Manifest v2 must: keep v1 immutable; carry the stage-alias map and `runner_binding` block so the extractor reports zero unresolved stages; the environment lock; the reconciled pins and the accepted-lineage preservation block above; and fold in the 8 November coverage matrix (one bound instance, the gap list) so blocked footprints stay explicit. CI points at v2 only after its own validation. Writing manifest v2 and runner v60 is Phase 2 implementation work (60 minutes owned execution in the plan); it is specified here and not started: the phase belongs to the integration cycle whose allowance is still pending, and coverage binding (the gap list's author decisions) feeds the same v2.

## Accounting

Analysis of existing records only: no owner run, no terrain attempt, no layout, no frozen file touched. New files: this record and one regression test. The 8 November status note in the repair plan remains as written; this document answers its open item.
