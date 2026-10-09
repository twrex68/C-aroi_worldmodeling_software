"""Chain v4 = chain v3m + the Polnaria set's producer names (Agent J, audit F66). A string patch with asserted anchors."""
import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
src = io.open("c1_s12_rollout_v3m.sh", encoding="utf-8").read()
reps = [
    ("# S12 ROLLOUT chain v3m (2026-09-29 15:xx, R106-5): chain v3 + the ROLLOUT_ISO override (--iso-mode), written as a SEPARATE\n",
     "# S12 ROLLOUT chain v4 (2026-09-29 23:3x, audit F66): chain v3m + the POLNARIA SET (Agent J): every producer that touches the sheet\n"
     "#   geometry in a new version reading it through `cearoi_s12_sheet_geom_v1` (the affine path bit-exact for the ten sheets, the\n"
     "#   azimuthal-equidistant path for Polnaria): Stage C v21, driver v34 (on v33), seam grade v4, glacial v3, plains v7, integrity\n"
     "#   v4, routing QA v3, plates v4, review plates v2, hill-cap check v4; unchanged: fjord regions v3, review sites v1, the fjord\n"
     "#   review v1. Every new version replays its predecessor's tracked output byte-for-byte on Alturasia (and Stage C on Kal\n"
     "#   Torith). v3m's text follows; usage and environment as v3m (ROLLOUT_ISO, ROLLOUT_DRIVER (default v34), ...).\n"
     "# S12 ROLLOUT chain v3m (2026-09-29 15:xx, R106-5): chain v3 + the ROLLOUT_ISO override (--iso-mode), written as a SEPARATE\n"),
    ('STAGE_C="l3_uplift_field_v20.py"', 'STAGE_C="l3_uplift_field_v21.py"                           # v4: the sheet-geometry adapter (Polnaria)'),
    ('DRIVER="${ROLLOUT_DRIVER:-l3_mountain_lem_v32.py}"', 'DRIVER="${ROLLOUT_DRIVER:-l3_mountain_lem_v34.py}"       # v4: v33 (the inverse resample, the handle fix) + the adapter'),
    ('SEAM="${ROLLOUT_SEAM:-l3_seam_grade_v3.py}"', 'SEAM="${ROLLOUT_SEAM:-l3_seam_grade_v4.py}"'),
    ('-- l3_glacial_v2.py --slug $slug', '-- l3_glacial_v3.py --slug $slug'),
    ('-- l3_plains_stage_v6.py --slug $slug', '-- l3_plains_stage_v7.py --slug $slug'),
    ('-- l3_drainage_integrity_v3.py --slug $slug', '-- l3_drainage_integrity_v4.py --slug $slug'),
    ('-- c1_terrain_routing_qa_v2.py --slug $slug', '-- c1_terrain_routing_qa_v3.py --slug $slug'),
    ('-- plates_sheet_build_v3.py --slug $slug', '-- plates_sheet_build_v4.py --slug $slug'),
    ('-- plates_review_v1.py --slug $slug', '-- plates_review_v2.py --slug $slug'),
    ('HCC="$RF/hill_cap_check_v3_${G}_$slug"', 'HCC="$RF/hill_cap_check_v4_${G}_$slug"'),
    ('step "hill_cap_check_v3_$slug" $T --authority "audit D27 / F40, D28 / F44" --why "the D27/D28 measure (v3) on the rollout build, $slug" \\\n    -- _s12_patchers/scratch_2026-09-26/hill_cap_check_v3.py',
     'step "hill_cap_check_v4_$slug" $T --authority "audit D27 / F40, D28 / F44" --why "the D27/D28 measure (v4) on the rollout build, $slug" \\\n    -- _s12_patchers/scratch_2026-09-26/hill_cap_check_v4.py'),
    ('--why "Stage C v20 for the rollout, $slug:', '--why "Stage C v21 for the rollout, $slug:'),
    ('--why "Stage D v32 for the rollout, $slug:', '--why "Stage D v34 for the rollout, $slug:'),
    ('--why "Stage E v2 for the rollout, $slug', '--why "Stage E v3 for the rollout, $slug'),
    ('--why "Stage F v6 for the rollout, $slug"', '--why "Stage F v7 for the rollout, $slug"'),
    ('--why "drainage integrity v3 for the rollout, $slug"', '--why "drainage integrity v4 for the rollout, $slug"'),
    ('--why "routing QA v2 for the rollout, $slug"', '--why "routing QA v3 for the rollout, $slug"'),
    ('usage: bash c1_s12_rollout_v3m.sh', 'usage: bash c1_s12_rollout_v4.sh'),
]
out = src
for old, new in reps:
    n = out.count(old); assert n == 1, f"anchor count {n}: {old[:70]!r}"
    out = out.replace(old, new, 1)
io.open("c1_s12_rollout_v4.sh", "w", encoding="utf-8", newline="\n").write(out)
print("wrote c1_s12_rollout_v4.sh", len(out), "bytes;", len(reps), "replacements")
