import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
row = ("| **Kethara (`20260929_r1`, THE REFIT: v32 hill headroom + seam v3 from the archived `20260927_v2` tiles; driver v33 + G5)** | "
"09:45–17:51 (30 Sep); 59 tiles copied, Stage D 7 h 48 (20 tiles re-rolled for KE-2, incl. the 4 M-cell group tile; 39 resumed), "
"seam → fjord review → plates; bookkeeping 18:02 | **ALL NINE GREEN; the seam grade's gates all true** | 0.04% / KE-2 0.0% / — | 97 "
"lones, 0 failures; 2 of 2 passes proven | alps 0.60 / 0.68; **Norway fjords 0.77 / 1.18 / 2.08 (as the v2 refit — the G5 fjord "
"detail kept)**; Andes 1.08 / 1.32 | 0.976 / 0.244 / 2.00 | **v32 on KE-2 (hill and valley, 2,039,732 cells; v30's fallback had kept "
"22% of the dissection): plain 5-cell relief p50 90 m (28 / 228), s 0.28, the mean 510 vs the ruled 506, 0% on the cap; the fjord "
"interior as the v2 refit (smooth 4.3%, 5-cell relief p50 213 m); the seam grade: island plateau 0.462 → 0.072 (12,646 km), the fjord "
"upland 0.196 → 0.135 (29,778 km), lone-cluster uplands 0.085 → 0.078, range + margin measured; 156 water-facing cliffs ≥ 50 km with "
"1,653 km graded; 4,874,206 cells changed against `20260927_v2` (|Δ| p50 / p90 / max 11 / 72 / 2,229 m).** Integrity unresolved "
"155,265 km² (0.39% of land), 5,975 sanctioned endorheic basins. Registry `GENERATION_REGISTRY_20260930_v5`; plates "
"`S12_rollout_v2/kethara_20260929_r1_review_crops.png`, `_seam_grade_plate.png`, `_fjord_review.png`. **THE KETHARA CANDIDATE IS "
"NOW `rf1/drainage_integrity_20260929_r1_kethara/kethara_elev_integrity.npy`.** |")
edits.append((A, "\n\n**F56 — Kethara's fjords:", "\n" + row + "\n\n**F56 — Kethara's fjords:"))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **THE ORDER FROM HERE (R106-3):** Maris finishes on v31"
h_new = ("     **21:4x, 30 Sep — KETHARA `20260929_r1` DONE 17:51 (ALL NINE GREEN; KE-2 90 m of relief, the G5 fjords kept) — its candidate\n"
"     now. KAL TORITH's refit runs from 18:02 (v33 + the case + G5; its group tile re-rolls; step 150 of 600 at 21:10, ~63 min per 50\n"
"     → done ~07:00, plates ~07:30, 1 Oct). Then all eleven candidates are final and the stitch (Stage H / I) follows.**\n" + h_old)
edits.append((Hf, h_old, h_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "Kethara then Kal Torith refits remain.**"
m_new = m_old + " **21:4x: Kethara `20260929_r1` DONE (all nine green) — candidate; Kal Torith's refit running (~07:30, 1 Oct), then the stitch.**"
edits.append((M, m_old, m_new))
G = "AGENTS.md"
g_old = "     refits remain, then the stitch.**"
g_new = g_old + " **Kethara `20260929_r1` DONE 17:51 (all nine green); Kal Torith's refit (~07:30, 1 Oct) is the last.**"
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
