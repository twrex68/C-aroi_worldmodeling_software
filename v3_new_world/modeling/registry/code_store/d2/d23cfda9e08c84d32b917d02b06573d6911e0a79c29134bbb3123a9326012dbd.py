import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f65 = """**F65 — Driver v33: the inverse isotropic resample (F64's Maris gap) and a Windows file-handle fix in the resume paths
(Agent H2, 2026-09-29 21:0x–22:5x; patcher `_s12_patchers/make_mountain_lem_v33.py` sha256 0fdc25c5…5f58, installed
`l3_mountain_lem_v33.py` sha256 66b8fee6…9ba2, `--check` identical; notes `<scratchpad>/agent_H2/NOTES.md`; plates
`S12_iso_v33/`, 5). The integrator re-ran the check (22:52) and read the numbers.**
- *The inverse resample (no new flag):* a tile with `fiso = len_y / len_x ≤ ISO_INV = 1 / ISO_MIN` (0.8; the E-W cell the
  coarser axis) now takes the mirror of the existing paths — 'coarse' resamples the ROWS DOWN to the E-W length (Hc =
  round(Ht × fiso); a 0.5 / fy gaussian along axis 0 then linear sampling; `own`, outlets, classes and held cells by the
  nearest row; gyy / gxy / area ÷ fy; the return by linear interpolation along y), 'fine' the COLUMNS UP to the N-S length
  (Wc = round(Wt / fiso); the geometry at the model columns' own latitudes; the return by a 0.5 × fx gaussian and
  interpolation). Every field (`own`, `ot` incl. the trunk, `cls_t`, `zs_t`, `km_t`, `dmf_t`, `u_t`, `accf_t`) takes the same
  mapping; the decision is planned in the main process (`_iso33_plan`, 1.9 s on Maris; planned = job values); inverse tiles
  add `|iso33:{axis, mode, fiso, model_hw}` to their signature and report `iso_factor` as measured with `resampled` true;
  the report gains `iso_inverse_v33` only when a tile takes the path; tiles with 0.8 < fiso < 1.25 stay native.
- *The handle fix (output-neutral, beyond the brief; checked):* v32's resume check `d_ = np.load(ck)` and `_grow`'s
  `pp = np.load(part_path)` left the last checkpoint open, and on Windows an open handle blocks `os.replace` / `unlink`
  — a re-rolled tile with an existing checkpoint, or a tile resumed from a partial, could not save (the agent's
  native-to-v33 resume test hit `WinError 5`; `test_partial.py` fails on v32 with `WinError 32`, passes on v33 bit-exact
  with a fresh run). This is the mechanism behind the memory's "a work folder cannot be reused across a signature change"
  (2026-09-26) and the "3 attempts of PermissionError" then. v33: two `with np.load(...)` blocks. A fresh run never takes
  either path; the ET and AU refits on v32 (7 tiles re-rolled on AU) saved without it, so the exposure is narrower than
  "every re-roll" — recorded, and the remaining refits (Sironia, Kethara, Kal Torith, and LP if its v32 run fails) go on
  v33, which is bit-exact with v32 on every sheet but Maris.
- *Bit-exact proofs (arrays, every report key, tile z and meta):* ET window [5017 3731 400 400] fine (fiso 1.45, rows up)
  v33 = v32; KT [3430 1907 500 500] fine (1.70) v33 = v32; KU [1850 3800 400 400] coarse (1.51, columns down) v33 = v32;
  v33 fresh = v33 seeded with the native run's tiles ("1 of 1 to run", no crash); v33 resumed from its own tiles "0 of 1".
- *Maris:* the tile plan (the driver's own code) — 8 tiles, ALL inverse (fiso 0.37–0.58; v32 ran every one native); the
  giant tile 0 [1204:7570, 869:6837] 37,992,288 native cells (fiso 0.417) → coarse 2,655 × 5,968 = **15,845,040** model
  cells (fine 91.1 M); totals coarse 16.09 M / native 38.51 M / fine 92.18 M. Runtime from a cost model fitted to 8
  production tiles (t = steps × cells × (0.295 + 0.01475 n_sub) µs; the diffusion substeps dominate): **coarse ≈ 12.2 h**
  (1.0 h per 50 steps), native 159 h (consistent with the 8.5 h without a checkpoint), fine 382 h. On the small window
  W1s [1700 4040 200 500] the coarse model ran 21.8× faster than native (103 s vs 2,237 s for 600 steps) and reads as
  the same landscape at 10 km (low-pass correlation 0.989, RMS 182 m), more dissected at small scale (bands 153 / 280 /
  327 m vs 132 / 255 / 329; coherence 0.25 vs 0.32; ETOPO at 0.634 km: Alps 0.21, Norway 0.29), the range mean 8% lower
  (1,957 vs 2,130 m; the record 1,492); the native raw model combs along its 0.24 km axis, the rows-down model does not;
  'fine' (5,662 s) gives the most parallel texture. *Limit:* Maris is rotated ~83°, so a tile's y cell length varies with
  latitude (0.15–0.37 km over the giant tile, 55–78°): one row factor per tile leaves the coarse model aspect 0.61–1.37
  (27% of domain cells outside 0.8–1.25; native 1.7–4.2 : 1) and the minimum cell sets n_sub ≈ 294, ~3× a uniform 0.63 km
  grid's. **Maris launched 22:53 on v33 `--iso-mode coarse` (chain v3m, the v1 field, fresh work `_work_rollout_maris_c2`;
  R106-5).**

"""
edits.append((A, "\n## 5. Successes", "\n" + f65 + "## 5. Successes"))
rows = ("| **Ela Tarëm (`20260929_r1`, THE REFIT: v32 + seam v3 from the archived `20260927_v2` tiles)** | 20:54–21:14 (29 Sep); 38 "
"tiles copied from the archive, Stage D 3.5 min (0 tiles re-rolled — no hill-kind region on ET; the fits re-run), then seam → "
"plates | **ALL NINE GREEN; the seam grade's gates all true** | 3.1% / ET-1 3.9%, ET-2 2.9%, ET-3 3.7% / — | 70 lones, 0 "
"failures, 2 acted; 5 of 5 passes proven | as `20260927_v2` | 0.964 / 0.270 / 1.84 | **the seam grade: island plateau 0.324 → "
"0.083 (3,417 km), the raised-plateau region 0.115 → 0.085, rough-country regions 0.093 → 0.077, lone-cluster uplands 0.121 → "
"0.078; 555,590 cells changed against the rollout surface (|Δ| p50 / p90 / max 4 / 83 / 1,995 m — the seams and their ramps).** "
"Integrity unresolved 177,625 km² (0.35% of land; the three intermountain valleys of R104-4 unchanged). Plates "
"`S12_rollout_v2/ela_tarem_20260929_r1_review_crops.png`, `_seam_grade_plate.png`. **THE ELA TARËM CANDIDATE IS NOW "
"`rf1/drainage_integrity_20260929_r1_ela_tarem/ela_tarem_elev_integrity.npy`** (the `20260927_v2` set stays as the record). |\n"
"| **Arisca-Ulthwain (`20260929_r1`, THE REFIT: v32 + seam v3 from the archived `20260927_v1` tiles)** | 21:28–22:46 (29 Sep); 57 "
"tiles copied, Stage D 48 min (7 tiles re-rolled for the hill-kind regions, `|hh32`; 50 resumed), then seam → fjord review → "
"plates | **EIGHT of nine green: `pass_route_proof` RED (4 of 7)** — complexes 5 (a 446 m back-climb, was 224), 8 (no route) and "
"11 (341 m, new) unproven: the hill regions' relief now crosses the approaches; recorded | 1.0% / UA-1 0.7%, UA-2…4 ≤ 0.05% / — | "
"74 lones, 0 failures, 1 acted; the lone-17 spike gone (`lone_no_spike_crater_moat` GREEN) | as `20260927_v1` | 0.978 / 0.265 / "
"1.92 | **v32 on UA-2 / UA-3 / UA-4 (hill and valley): plain 5-cell relief p50 129 / 137 / 110 m (UA-4 was 5 m), s 0.38 / 0.30 / "
"0.64, the means met to 0.1%, ≤ 0.08% on the cap; the seam grade: island plateau 0.505 → 0.103 (3,925 km), the raised-plateau "
"region 0.157 → 0.088, plateau stamps 0.081 → 0.058, the fjord upland 0.151 → 0.118; 1,736,249 cells changed against the rollout "
"(|Δ| p50 / p90 / max 18 / 219 / 2,552 m).** Integrity unresolved 307,644 km² (0.5% of land). Plates "
"`S12_rollout_v2/arisca_ulthwain_20260929_r1_review_crops.png`, `_seam_grade_plate.png`, `_fjord_review.png`. **THE "
"ARISCA-ULTHWAIN CANDIDATE IS NOW `rf1/drainage_integrity_20260929_r1_arisca_ulthwain/arisca_ulthwain_elev_integrity.npy`.** |")
edits.append((A, "\n\n**F56 — Kethara's fjords:", "\n" + rows + "\n\n**F56 — Kethara's fjords:"))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **THE ORDER FROM HERE (R106-3):** Maris finishes on v31"
h_new = ("     **23:0x, 29 Sep:** driver **v33** delivered and checked (F65: the inverse resample for E-W-coarser tiles + the Windows\n"
"     handle fix in the resume paths; bit-exact with v32 elsewhere). **Maris launched 22:53 on v33 coarse** (chain v3m, work\n"
"     `_work_rollout_maris_c2`, ~12 h for the 15.8 M-cell giant tile). The refits: **Ela Tarëm `20260929_r1` DONE 21:14 (all nine\n"
"     green) and Arisca-Ulthwain `20260929_r1` DONE 22:46 (eight of nine)** — both candidates now (F55 rows); LP's refit runs on\n"
"     v32 (from 22:46); a waiter then runs Sironia, Kethara and Kal Torith on **v33** (`ROLLOUT_DRIVER=l3_mountain_lem_v33.py`)\n"
"     and reruns LP on v33 if its v32 run fails. Agent J builds the Polnaria set (F64). Plates `S12_rollout_v2/`.**\n" + h_old)
edits.append((Hf, h_old, h_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "The six refits run now (`20260929_r1`).**"
m_new = (m_old + " **23:0x: driver v33 (F65) checked; Maris launched on v33 coarse (~12 h). Refits DONE: Ela Tarëm `20260929_r1` "
"(all nine green) and Arisca-Ulthwain `20260929_r1` (eight of nine) — THE CANDIDATES for those two sheets are now the `_r1` "
"integrity arrays; LP running, then Sironia, Kethara, Kal Torith on v33.**")
edits.append((M, m_old, m_new))
G = "AGENTS.md"
g_old = "then rolls on v33 coarse. The six refits (`20260929_r1`) run meanwhile.**"
g_new = (g_old + " **23:0x: v33 checked (F65) — Maris on v33 coarse from 22:53; the ET and AU refits DONE (their `20260929_r1`\n"
"     integrity arrays are the candidates now); LP, Sironia, Kethara, Kal Torith follow (the last three on v33).**")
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
