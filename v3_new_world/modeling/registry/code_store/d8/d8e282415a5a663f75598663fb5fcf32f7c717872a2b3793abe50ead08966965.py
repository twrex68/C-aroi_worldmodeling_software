import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
rows = ("| **Karas Guran (`20260929_v1`, R106 pipeline)** | 16:55–18:52 (29 Sep); Stage C 16:55–16:59, Stage D 16:59–18:33 (5,620 s; 47 "
"tiles in 118 groups, fresh), tiles archived, the continuation 18:37–18:52; cells 1.86 × 1.70 km (step 1.78, finer axis; the case "
"inactive) | **ALL NINE GREEN; the seam grade's gates all true** | 0.9% / KG-1 5.3% (hills 2.5%), KG-3 3.7%, KG-2 0.03% / — | 48 "
"lones, 0 failures, 0 acted; 15 pass complexes (2 one-sided): 13 of 13 two-sided proven | alps 0.78 / 0.83; Himalaya 0.78 / 0.96; "
"Andes 1.23 / 1.22; the rift district's family (939,919 cells, Ethiopian-rift anchor) 2.75 / 2.40 / 1.46 | 0.980 / 0.245 / 2.04 | "
"**v32 on KG-2 (rolling, 931,453 cells): λ 0.23, s 0.34, plain 5-cell relief p50 100 m (28 / 229), the mean 515 vs the ruled 514, "
"0.03% on the cap; the seam grade: island plateau 0.168 → 0.073 (3,068 km), lone-cluster upland 0.147 → 0.085 (9,641 km), the "
"raised-plateau region 0.055 (under the keep budget), range + margin 0.302 measured, not graded; 0 new closed basins.** "
"Integrity: unresolved 122,471 km² (0.2% of land), 13,851 sanctioned endorheic basins (1,246 km²), the worst basins 7,659 / "
"14,610 / 5,223 km²; 40 gorges > 150 m (cut max 772); the island contract 23 bodies (7 kept plain, 23%); the range mean 2,807 m "
"(record 3,592); tile seams p95 355 m (land 538). Registry `GENERATION_REGISTRY_20260929_v3`; plates "
"`S12_rollout_v2/karas_guran_20260929_v1_review_crops.png`, `_seam_grade_plate.png`, `karas_guran_v17_*`. **The rolled surface: "
"`rf1/drainage_integrity_20260929_v1_karas_guran/karas_guran_elev_integrity.npy`.** |\n"
"| **Kal Ushar (`20260929_v1`, R106 pipeline; `--iso-mode coarse` by R106-6)** | 19:02–20:32 (29 Sep); Stage D 4,502 s (9 tiles in "
"10 groups, fresh) on the coarser axis (1.43 km isotropic; fiso 1.37 → the columns resampled down); cells 1.43 × 1.05 km (step "
"1.24; the case inactive) | **ALL NINE GREEN; the seam grade's gates all true** | 0.3% / KU-1a 1.9%, KU-1b 1.6%, KU-1c 0.03% / "
"— | 48 lones, 0 failures, 1 acted; 5 pass complexes (3 shaped, 1 one-sided, 2 small): 2 of 2 two-sided proven | alps 0.70 / "
"0.95 / 1.30 (1.49 M cells); Basin and Range 0.82 / 0.95; Colorado Plateau 1.64 / 1.86 | 0.978 / 0.244 / 2.46 | **v32 on KU-1c "
"(hill and valley, 1,883,113 cells): λ −0.19, s 0.31, plain 5-cell relief p50 72 m (16 / 211), the mean 372 vs the ruled 374, "
"0.03% on the cap; the seam grade: the raised-plateau regions 0.167 → 0.099 (11,280 km), plateau stamps 0.057 → 0.052, range + "
"margin 0.155 measured; 0 new closed basins.** Integrity: unresolved 221,934 km² (1.2% of land; an 89,144 km² / 303 m interior "
"basin), 868 sanctioned endorheic basins; 40 gorges > 150 m; the island contract 6 bodies (2 kept plain); the range mean 1,764 m "
"(record 2,130); tile seams p95 64 m (land 310). Registry `GENERATION_REGISTRY_20260929_v4`; plates "
"`S12_rollout_v2/kal_ushar_20260929_v1_review_crops.png`, `_seam_grade_plate.png`. **The rolled surface: "
"`rf1/drainage_integrity_20260929_v1_kal_ushar/kal_ushar_elev_integrity.npy`.** |")
edits.append((A, "\n\n**F56 — Kethara's fjords:", "\n" + rows + "\n\n**F56 — Kethara's fjords:"))
f64 = """**F64 — Two gaps found when the last sheets ran (2026-09-29 evening): the driver never resamples a tile whose E-W cell
is the coarser axis (Maris), and no S12 producer knows Polnaria's azimuthal-equidistant frame.**
- *Maris (the isotropic resample):* the driver's tile resample (`_tile_job`) fires only for `fiso = len_y / len_x ≥ ISO_MIN`
  (1.25): 'fine' resamples the rows up to the E-W length, 'coarse' the columns down to the N-S length; a tile with
  `fiso < ISO_MIN` runs NATIVE and reports `iso_factor` 1. Maris's cells are 0.255 km N-S × 0.634 km E-W (fiso 0.40): its
  ~37 M-cell native group tile (aspect 0.4) ran 8.5 h on v31 and 3 h on v32 `--iso-mode coarse` (R106-5) without a first
  50-step checkpoint — the coarse run was the fine run. Both were stopped (the second at 20:5x; no Stage D folder was
  written either time; the Stage C field stands). Kal Ushar (fiso 1.37) DID take the coarse branch (R106-6 as intended).
  *Fix (in build, Agent H2 → driver v33):* the inverse case — for `fiso ≤ 1 / ISO_MIN`, 'coarse' resamples the rows DOWN
  to the E-W length (Maris ≈ 15 M model cells, ~8 h by Kal Torith's rate), 'fine' the columns UP to the N-S length; tiles
  with `1 / ISO_MIN < fiso < ISO_MIN` stay native; every other path bit-exact (proofs on ET, KT, KU windows). Maris then
  rolls once on v33 coarse (R106-5) with its v1 field.
- *Polnaria (the polar sheet):* Stage C v20 fails at once (`NativeTransform.from_json(rf1/c1/refit_drymatched_20260918/
  polnaria/candidate_transform.json)`: no such file; run log `20260929T204728_l3_uplift_field_v20_953663`), and every S12
  producer in the chain takes its geometry the same way (an affine lat/lon model with per-row steps). Polnaria lives on
  its fitted azimuthal-equidistant frame (`cearoi_native_geom_v1.PolnariaAzeq`, fit `polnaria_20260918_v4/fit2`), which
  the S8 heights producer handled with a per-cell frame (`l3_detail_sheets_v1.geom_from_azeq`); the S12 rebuild never
  reached Polnaria before tonight (last in every sequence). *Fix (in build, Agent J):* a shared sheet-geometry adapter
  (`cearoi_sheet_geom_v1`: the affine path delegating bit-exactly for the ten sheets, the azeq path for Polnaria) and new
  versions of every producer that touches the geometry (Stage C v21, driver v34 on v33, seam v4, glacial v3, plains v7,
  integrity v4, QA v3, plates / review / hill cap as needed), each by a patcher with a bit-exact proof on a non-Polnaria
  sheet, then Polnaria's Stage C and a Stage D window as the proof; chain v4 names them. Polnaria's 20% polar reduction
  (R6/R8) is a later step, not part of this.
- *State at 21:0x:* Alturasia, Karas Guran and Kal Ushar are rolled on the R106 pipeline (their F55 rows); the six refits
  run (ET → AU → LP → Sironia → Kethara → Kal Torith, `20260929_r1`); Maris and Polnaria wait for v33 / the Polnaria set.

"""
edits.append((A, "\n## 5. Successes", "\n" + f64 + "## 5. Successes"))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **THE ORDER FROM HERE (R106-3):** Maris finishes on v31"
h_new = ("     **21:0x, 29 Sep — STATE:** Karas Guran `20260929_v1` DONE 18:52 and Kal Ushar `20260929_v1` DONE 20:32 (coarse axis,\n"
"     R106-6): BOTH ALL NINE GATES GREEN with the seam grade's gates true (F55 rows). Polnaria FAILED at Stage C (no azeq geometry\n"
"     in the S12 producers — audit F64; Agent J builds the Polnaria set: `cearoi_sheet_geom_v1` + new producer versions + chain\n"
"     v4). Maris's `--iso-mode coarse` run was STOPPED at 20:5x: the driver never resamples a tile whose E-W cell is the coarser\n"
"     axis (fiso 0.40), so the run was the fine run again (F64; Agent H2 builds driver v33 with the inverse resample; Maris then\n"
"     rolls once on v33 coarse: `ROLLOUT_ISO=coarse ROLLOUT_FIELD=uplift_field_20260927_v1_maris ROLLOUT_DRIVER=l3_mountain_lem_v33.py\n"
"     bash c1_s12_rollout_v3m.sh maris 20260929_v1 <scratchpad>/_work_rollout_maris_c2`). THE REFITS RUN NOW (task bzgjegobw:\n"
"     ela_tarem → arisca_ulthwain → lp → sironia → kethara → kal_torith, tag `20260929_r1`, logs `logs/refit_<slug>_20260929_r1.log`,\n"
"     each archived and registered; stops at the first failure). Plates of the R106 sheets: `S12_rollout_v2/`.**\n" + h_old)
edits.append((Hf, h_old, h_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "One orchestrator now runs Karas Guran's continuation → Kal Ushar (coarse) → Polnaria → the six refits; Maris runs beside it.**"
m_new = (m_old + " **21:0x: Karas Guran and Kal Ushar DONE, all nine gates green (`S12_rollout_v2/`). Polnaria FAILED at Stage C (no "
"azeq geometry in the S12 producers; Agent J builds the Polnaria set, audit F64). Maris's coarse run STOPPED (the driver does not "
"resample E-W-coarser tiles; Agent H2 builds driver v33). The six refits run now (`20260929_r1`).**")
edits.append((M, m_old, m_new))
G = "AGENTS.md"
g_old = "Alturasia `20260929_v1` DONE 17:14 (the first R106 sheet: v32 + seam v3).**"
g_new = (g_old + " **Karas Guran (18:52) and Kal Ushar (20:32, coarse axis) DONE, ALL NINE GREEN. Polnaria FAILED at Stage C: the S12\n"
"     producers have no azeq geometry (audit F64) → Agent J builds `cearoi_sheet_geom_v1` + new producer versions + chain v4. Maris's\n"
"     coarse run STOPPED: the driver never resamples a tile whose E-W cell is the coarser axis (F64) → Agent H2 builds driver v33; Maris\n"
"     then rolls on v33 coarse. The six refits (`20260929_r1`) run meanwhile.**")
edits.append((G, g_old, g_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor not unique in {f}: {old[:60]!r}"
for f, old, new in edits:
    texts[f] = texts[f].replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
