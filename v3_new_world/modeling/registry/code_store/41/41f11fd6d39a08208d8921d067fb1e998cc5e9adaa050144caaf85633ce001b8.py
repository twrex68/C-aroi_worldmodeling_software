import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f62 = """**F62 — Seam grade v2 (`l3_seam_grade_v2.py`, sha256 e7e36579…dba8; Agent I, 2026-09-29 12:2x–14:0x; plates
`S12_seam_grade_v2/`, 28; notes agent_I NOTES v2 section; table `runs_v2/table_v2final.txt`). The integrator read the
Pantal north / south and canyon-patch plates and the numbers (14:1x): the outward ramp and the canyon patches are right;
the island-plateau class stays above 0.15 on every sheet, so ONE more iteration (v3) is ordered before it rolls; the four
remaining sheets' Stage C + D (v32) were launched meanwhile in stop-after-D mode (chain v3, 14:2x).**
- *v2 as built:* the ramp runs from w/3 inside the seam to 2w/3 outside — no cut-back; a foot cell raised above its field
  ceiling LIFTS the ceiling (saved per cell in `<slug>_seam_ceiling_lift.npz`, per unit in the report; two gates:
  exceedance only on lifted cells, nothing above a lifted ceiling); R91 margin cells may be feet; range stamps and frozen
  cells bit-exact; the per-island plateau cover (land ≥ 0.85 × the contract level) reported before / after beside the
  R100-3 target; the water patches (R106-4) at the natural grade G_nat 0.066–0.071 — half canyons 2–6 km wide with 2–3
  branches at the head, half gentle grades w = D / G_nat, forms and widths per cliff; `--apron-frac` default 0 (range
  fronts `measured_not_graded`; the graded-class gate covers only graded classes); the drainage repair up to 8 passes
  (0 new closed basins ≥ 5 cells / 0.5 m on all four sheets). Defects found and fixed on the way: the texture median
  counted the sea at 0 m (single coastal cells +2.7 km on Kethara); v1's two-way edge move filled LP / Kethara fjords by
  up to 2.2 km near seams and raised coasts into new cliffs (now: a feature cell rises only by its ±8 km neighbourhood's
  shortfall, fjord-upland own sides only lowered, a cap of 0.15 × the distance above the nearest water); a lake-facing
  fjord upland cut 2.2 km deep (the ramp now narrows as a whole); 1-cell breach slots widened into valleys, round
  restore rings. Null (`--dry`) bit-exact on ET and Kethara; deterministic (ET twice).
- *Numbers (extreme share of the interior seams, before → after):* island plateau Sironia 0.317 → **0.165**, ET 0.324 →
  **0.186**, LP 0.619 → **0.291**, Kethara 0.452 → **0.220** (of which the kept-sharp 0.08–0.10, no room (the sea within
  the ramp's reach) LP 0.071, and graded-but-still-extreme 0.06–0.13); fjord upland LP 0.149 → 0.126, Kethara 0.187 →
  0.155; raised-plateau region Sironia 0.101 → 0.084; the other graded classes ≤ 0.117; whole sheet Sironia 0.135 →
  0.096, ET 0.149 → 0.143, LP 0.098 → 0.082, Kethara 0.114 → 0.085. Units: Pantal north 0.287 → 0.174 (ramp width p50
  68 km, drop p50 1,840 m), Pantal south 0.640 → **0.217** (v1 0.103), Enidar 0.91 / 0.76 → **0.52 / 0.53** (v1 0 / 0),
  Vanter 0.937 → 0.347, Majoranas 0.303 → 0.189, Grand Sol 0.998 → 0.203. Cells changed 33,839 (ET) – 542,614
  (Sironia); the largest changes −1,283 / +1,564 m (Sironia), −2,326 / +1,666 (LP; the largest lowerings are the water
  canyons' mouths, the largest raises the foot at the seam lifted ~0.74 of the drop) — plateau scale, not ±3 km. Ceiling
  lifts: Sironia 211,349 cells (median / p90 / max 305 / 775 / 1,291 m; Pantal north 96,267 cells), ET 1,059, LP 28,652,
  Kethara 65,517. Plateau cover: Pantal 0.2605 → 0.2601 (target 0.57 — already under it before the grade), Enidar
  0.054 → 0.051; the worst drops Nimersa 0.518 → 0.459 (LP), ISL-050 0.863 → 0.716 (Kethara). Water patches: Sironia 18
  canyons + 20 gentle, 335.7 km; ET 47 + 48, 432 km; LP 103 + 101, 1,027 km; Kethara 160 + 153, 1,658 km — the 5% / 10%
  shares met. No lone under 200 m prominence.
- *Why the island class misses 0.15 (the agent's diagnosis, read against the plates):* the kept-sharp 10–12% is inside
  the measure by construction; where the sea is within the ramp's reach there is no room to grade outward; where the
  input's river runs along the foot the raised foot dams it and the repair re-opens it as a steep notch (Enidar, Pantal
  south — v1's cut-back avoided both); seams in valleys between two uplands (Majoranas) only v1's valley fill graded.
  *Ordered for v3:* an ADAPTIVE ramp position per stretch — v2's outward placement where the plain has room, shifted
  inward by the shortfall (v1's cut-back, only as far as needed) where the outward part has no room or would dam a
  foot-following river; the keep-share default 0.10; the valley fill allowed where the valley has no channel above the
  threshold; target ≤ 0.15 on Sironia and ET at least. Chain v3 names `l3_seam_grade_v3.py` (`ROLLOUT_SEAM`) and
  `KEEP` 0.10.
- *Limits recorded:* LP Vanter shows E-W streaks on the raised fjord-upland foot at native zoom (Stage D's own E-W
  valleys carried as texture and re-cut by the engine transient on LP's 2.25 × 1.84 km cells); the changes are large by
  design (the foot at the seam rises up to ~1.7 km with its ceiling); the grade is measured after Stage D, not after E / F;
  the lone check is a proxy; Maris-type cells untested.

"""
edits.append((A, "\n## 5. Successes", "\n" + f62 + "## 5. Successes"))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **THE ORDER FROM HERE (R106-3):** Maris finishes on v31"
h_new = ("     **SEAM v2 CHECKED 14:1x (audit F62; `l3_seam_grade_v2.py` sha256 e7e36579…dba8): the outward ramp with the foot's\n"
"     ceiling lifted, the canyon / gentle coast patches; the island-plateau class still 0.165–0.291 → v3 ordered (the adaptive\n"
"     ramp position, keep 0.10). MEANWHILE (14:2x) the four remaining sheets' Stage C + Stage D (driver v32, hill headroom\n"
"     margin=150;sloc=30) run in order under chain v3's stop-after-D mode — `ROLLOUT_STOP_AFTER_D=1 bash c1_s12_rollout_v3.sh\n"
"     <slug> 20260929_v1 <scratchpad>/_work_rollout_<slug>` for alturasia, karas_guran, kal_ushar, polnaria, logs\n"
"     `logs/rollout_<slug>_20260929_v1.log`, each sheet's tiles archived after its Stage D — in PARALLEL with Maris's v31 Stage D\n"
"     (the tracked runner's claim risk is only the seconds between a driver creating its out folder and its provenance:\n"
"     the driver writes its folder at the END). When seam v3 is in and checked: rerun the chain per sheet WITHOUT the\n"
"     stop flag (the guards skip C and D) → seam grade → E … hill cap → the report; then the refits.**\n" + h_old)
edits.append((Hf, h_old, h_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor not unique in {f}: {old[:60]!r}"
for f, old, new in edits:
    texts[f] = texts[f].replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
