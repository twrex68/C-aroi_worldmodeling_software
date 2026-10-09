"""Scratch (2026-09-26, handoff): archive_catalogue_20260926.json -> _v2.json.
The first tracked archive run (05:00) left 65 of the 162 archive folders without a description (mostly S12-1..S12-5
prototypes and Stage D work folders). This adds one for each (read from the folder's own report.json and the matching
root log), plus the handoff-check folder. v1 stays as the record; the archiver takes v2 with --catalogue."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
v1 = json.loads((HERE / "archive_catalogue_20260926.json").read_text(encoding="utf-8"))
ADD = {
    # S12-2 (Stage A anchors, Stage G pilot) -- 2026-09-24
    "anchors_test": "2026-09-24 Stage A: the first c1_dem_anchors_v1 run (R85-1, ADQ-81 a) on the etopo_test windows: anchors.json + the 1 km window plate. Superseded by rf1/dem_anchors_20260924_v1.",
    "etopo_test": "2026-09-24 Stage A: the first c1_etopo_windows_v1 OPeNDAP subsets (Kauai, Maine coast, Reunion; ETOPO 2022 30 arc-second, NOAA NCEI doi:10.25921/fd45-gt74). Superseded by rf1/etopo2022_windows_20260924_v1.",
    "null_lp": "2026-09-24 Stage G pilot: the shoreline-feather v1 NULL run on LP (amplitude 0; the protected cells bit-exact).",
    "trial_lp_a100": "2026-09-24 Stage G pilot: shoreline-feather v1 trial on LP at amplitude 100 m (before the v2/v3 feather candidates of dossier S12-2).",
    # S12-3 (lake lobes, Stage C/D first builds) -- 2026-09-24
    "lobe_null": "2026-09-24 l3_lake_lobe_v1 on LP with frac 0 (the null run; R86 ADQ-85).",
    "lobe_f08": "2026-09-24 l3_lake_lobe_v1 on LP with frac 0.08 (the share R87 later ruled, ADQ-86).",
    "lobe_f08b": "2026-09-24 l3_lake_lobe_v1 on LP with frac 0.08 on the feather core cearoi_shore_feather_v4 (lobe_f08: v3).",
    "uplift_lp": "2026-09-24 the first Stage C scratch field (l3_uplift_field_v1, LP), input of lem_sanity.",
    "uplift_lp2": "2026-09-24 Stage C scratch field, second form (LP), input of lem_sanity2.",
    "lem_sanity": "2026-09-24 driver l3_mountain_lem_v1 sanity run on LP window 2788/2088/1024x1024 (field uplift_lp).",
    "lem_sanity2": "2026-09-24 driver l3_mountain_lem_v1 sanity run on the same window with field uplift_lp2.",
    # S12-4/5 (sweep, range atlas, lone clusters, driver v2-v4) -- 2026-09-24/25
    "sweep_test": "2026-09-24 the first Stage D sweep test (t1) on the LP himalayan window: D x acc_crit ratios against the Himalaya-front ETOPO window (R87 ADQ-87 sweep prototype).",
    "t_D2": "2026-09-24 driver l3_mountain_lem_v2 timing test on LP window 3840/2752/1024x1024 (field uplift_field_20260924_v1_lp), D = 2, 3 steps (18 s).",
    "t_D20": "2026-09-24 the same timing test with D = 20 (3 steps, 115 s: the implicit diffusion cost).",
    "atlas": "2026-09-24 the range-atlas plates per sheet (scratch copies of the S12 range atlas, R88; CEAROI_S12_RANGE_ATLAS_2026-09-24.md).",
    "proposal": "2026-09-24 the range-type proposal plates per sheet (R88 mountain types re-ruled per range) and a check plate.",
    "lonec": "2026-09-24 c1_lone_cluster_candidates_v1 (R89-5/6) on ET and Polnaria: gap 0.75 stamp widths, >= 6 stamps.",
    "lonec_0.2": "2026-09-24 the same lone-cluster candidates at gap 0.2 stamp widths (scratch variant).",
    "lonec_0.35": "2026-09-24 the same at gap 0.35 (scratch _tmp_lc.py) with a side-by-side plate (both.png).",
    "ku_circles": "2026-09-25 c1_author_circles_extract_v1 (R90-5) on Kal Ushar from the author's 'KU additional Mountains circled' image: R7 60% rule candidates, lone clusters, plate.",
    "uf2_lp": "2026-09-25 Stage C v2 scratch field (LP), input of lem4_smoke.",
    "lem3_smoke": "2026-09-25 driver l3_mountain_lem_v3 smoke test on LP window 2112/4992/512x512.",
    "lem4_smoke": "2026-09-25 driver l3_mountain_lem_v4 smoke test on LP window 3840/2752/512x512 (field uf2_lp).",
    "score_lp": "2026-09-25 c1_v17_window_score_v1 on the S12-5 LP candidate (mountain_lem_20260925_v2_lp / heights_v17_20260925_v2_lp): the three calibrated windows (R88 criterion).",
    # the fix-round testbed work folders and QA windows -- 2026-09-25
    "t_D_work": "work folder of t_D (Stage D tile checkpoints).",
    "t_Dfine_work": "work folder of t_Dfine.",
    "t_Dfocus_work": "work folder of t_Dfocus.",
    "t_Dfront_work": "work folder of t_Dfront.",
    "qa_win_D": "2026-09-25 routing-QA window test on t_D (the Stage D output), LP 1000/3300: grid alignment 2.063, density 0.264. The report's producer field reads c1_terrain_routing_qa_v1.",
    "qa_win_E": "2026-09-25 routing-QA window test on t_E (the glacial output).",
    "qa_win_R": "2026-09-25 routing-QA window test on the RECORD surface of the same window (rec_win.npy): the baseline.",
    "qa2_win_D": "2026-09-25 the second QA round on t_D (alignment 2.079, density 0.265).",
    "qa2_win_F": "2026-09-25 the second QA round on t_F (the Stage F output): alignment 3.217, density 0.281.",
    "qa2_win_R": "2026-09-25 the second QA round on the record window.",
    "qa_v2lp_win": "2026-09-25 QA on t_F (lp_elev_v17), the first of the pair (alignment 3.234, density 0.280).",
    # the R94 fjord calibration work folders -- 2026-09-25
    "p_D_work": "work folder of p_D.",
    "p12c_D_w": "work folder of p12c_D.",
    "p12T4_w": "work folder of p12T4 (log _p12T4.log).",
    "p12T8_w": "work folder of p12T8.",
    "p12T15_w": "work folder of p12T15.",
    "p12T25_w": "work folder of p12T25.",
    "p12bT35_w": "work folder of p12bT35 (the calibration run: hull deficit 349 m / carved share 34% / 24% against Norway 311 m / 27% / 10.5%).",
    "p12bT50_w": "work folder of p12bT50.",
    "p12w60_0_30_w": "work folder of p12w60_0_30 (the adopted warp).",
    "p12w90_0_40_w": "work folder of p12w90_0_40.",
    "pf2_D_w": "work folder of pf2_D.",
    "pf3_D_w": "work folder of pf3_D.",
    "pf3_review": "2026-09-25 the R94 fjord review plate of pf3 (the calibrated setting: T 35 Myr, 60 km warp).",
    "pet_D_w": "work folder of pet_D.",
    "pet2_D_w": "work folder of pet2_D.",
    "pet3_D_w": "work folder of pet3_D.",
    "pet4_D_w": "work folder of pet4_D (ET west lone cluster, lone clock 20 Myr).",
    "pet5_D_w": "work folder of pet5_D.",
    "pcan_D_w": "work folder of pcan_D.",
    "ufv12_et_test": "2026-09-25 the Stage C v12 scratch field on ET (the canyon apron attempt later rejected, F26).",
    "pcan2_D": "2026-09-25 driver v12 on the large-canyon window 1250/2050/560x600 with the v12 field (ufv12_et_test), canyon plateau T 25 Myr: the F26 failure (straight D8 channels on the apron).",
    "pcan2_D_w": "work folder of pcan2_D.",
    "v11t_a_w": "work folder of v11t_a.",
    "v11t_b_w": "work folder of v11t_b.",
    "v11t_c_w": "work folder of v11t_c.",
    "v11t_d_w": "work folder of v11t_d.",
    # chain N and the review -- 2026-09-26
    "et_int3": "2026-09-26 00:05 l3_drainage_integrity_v3 first run on the chain N ET surface (untracked test): 18.26% of the land in depressions before, 0.217% (108,939 km2, 135 depressions) unresolved after (F29).",
    "pdis_D": "2026-09-26 driver v12 with family roughness v1 (start relief 40 m, uplift variation 0.3) on the ET dissected window 5690/3150/620x640: the F27 fix as first tried (later found 'crumpled', F30).",
    "pdis_D_w": "work folder of pdis_D.",
    "lone148": "2026-09-26 the D24 window 1880/6040/180x190 on LP (field uplift_field_20260926_v4_lp): dbg = a debug copy of the driver (_scratch_dbg_lem.py) printing lone 148's start/target; v14 = driver v14 (the gate stays red: 30 px flat at 314.2 m); v15 = driver v15 ('start above target', does not reach a plateau lone; NOT used, F39); _wv14/_wv15 their tiles.",
    # this handoff
    "handoff_checks": "2026-09-26 handoff checks: r07_ABCD.png + r07_EtoV13.png (all twelve R07 tests measured with r07_measure.py: A 0.402, B 0.383, C 0.515, D 0.407, E 0.394, F 0.382, G 0.224, H 0.380, I 0.360, J 0.381, K 0.385, V13 0.375 -- corrects audit F30), fjord_metrics_lp_v5.json (the LP v5 fjord band on the calibration window: final 328 m / 31% / 22.5% vs Norway 311 m / 27% / 10.5%; ADQ-104), uncatalogued_probe.txt (the folder survey behind this catalogue v2).",
}
clash = [k for k in ADD if k in v1 and v1[k]]
assert not clash, clash
v2 = dict(v1)
v2.update(ADD)
out = HERE / "archive_catalogue_20260926_v2.json"
assert not out.exists(), "v2 exists"
out.write_text(json.dumps(v2, indent=1, ensure_ascii=False), encoding="utf-8")
print("wrote", out, len(v2), "entries (+%d)" % len(ADD))
