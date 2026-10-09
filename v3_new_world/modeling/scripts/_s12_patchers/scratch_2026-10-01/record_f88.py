import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f88 = """**F88 — The pre-flight CHECKED (independent Sonnet checker, runbook §15 + X-1, 2026-10-01 20:10–20:25;
`<scratchpad>/checker_bathy/`). Every number in F87 is CONFIRMED with the checker's own code. There is no disagreement. The R-4
and R-5 failures are real and reproduce. QA v4 is INSTALLED.**
- *Confirmed:*
  - the pins;
  - the confidence counts (209 / 310 / 422);
  - the Kethara mouth: the checker rebuilt its catchment with its own pointer-jumping, 2,553,631.61 km², every cell sea-bound in L8
    — a real 2.55 M km² basin, LOW only for want of an L8 counterpart;
  - the census, after allowing for 4-dp share rounding (5 tiles below 5e-5);
  - the R-4 costs, the R-7 extrapolation, the R-8 null and the R-9 numbers;
  - a C2p rerun in a separate process: EQUAL.

  It adds one point: the Solis totals stay put because the ranking is rationed to the ~30% target, while 15 of 18 islands change
  their barrier km with the wind.
- *R-1 explained (X-1): a GATE-DEFINITION error, not a QA v4 error.*
  - The proof tested `q4[~(q3>0)] == 0`, which counts NEGATIVE discharge as "zero".
  - Kal Ushar has **1,489 negative-discharge cells**, the same set in v3 and v4. They sit in a lake area at y 2329–2487, x
    3093–3186: 1,469 lake cells, 20 land. L8's `runoff_mm_yr` is negative on 1,312 cells there (AET > P; min −731.7 mm/yr), and the
    QA accumulates runoff with no clip at zero.
  - The zero sets are identical (33,499,951 cells each, none crossing), and v4 = v3 × 0.5891129 to 1.093e-07 over every non-zero
    cell, negatives included.
  - The intended invariant therefore holds in full. **`c1_terrain_routing_qa_v4.py` (d96f81d2…) and its patcher
    `_s12_patchers/make_terrain_routing_qa_v4.py` (fadb9241…) are installed.** The patcher's `--check` regenerates v4 from v3
    (6d4d70db…) identically.
  - New QA runs use v4. The recorded v3 metrics stand as biased ×1.6975 (D37) until re-run.
- *New defect D38* (below): the QA's discharge goes negative over net-evaporating lakes.
- *Still open from F87:* the tiling findings (non-local selection; locked cells off by a float32 ulp). Worker B1 is designing tile
  engine v3 and a pre-flight runbook v2, and they must pass before any real recipe runs.

"""
edits.append((A, "\n## 5. Successes", "\n" + f88 + "## 5. Successes"))
d38 = """- **D38 — The routing QA's discharge goes NEGATIVE over net-evaporating lakes (found 2026-10-01 by the pre-flight checker, X-1).**
  `c1_terrain_routing_qa_v{3,4}` accumulates L8's `runoff_mm_yr` (P − AET; negative where AET > P, e.g. Kal Ushar: 1,312 cells,
  min −731.7 mm/yr) without a lake water balance or a clip, so downstream cells can carry Q < 0 (Kal Ushar: 1,489 cells, min
  −0.65 m³/s on the v3 basis). L8's own `Q_ann_m3s` has no negatives. Effect: the QA's river masks and mouth Q are slightly
  wrong downstream of such lakes; the terrain is unaffected. Fix: in the medium update's terrain-derived routing (M-5), give lakes a
  water balance (evaporative loss capped by inflow), or clip at the lake outlet — a design choice recorded, not made here.

"""
edits.append((A, "\n## 7. Data and intermediates", "\n" + d38 + "## 7. Data and intermediates"))
H = "CEAROI_S12_HANDOFF_BATHYMETRY_MEDIUM_2026-10-01.md"
h_old = "*This handoff is updated in place by the sending integrator as the §3 items land, each with a dated line under this one.*\n"
h_new = h_old + ("\n- **2026-10-01 ~20:30 — §5.3 RESOLVED (F88).** The pre-flight checker confirmed every F87 number. R-1 was a gate-definition "
"error: negative discharge over net-evaporating lakes was counted as \"zero\" (new defect **D38**, for M-5). **`c1_terrain_routing_qa_v4` "
"is INSTALLED** (d96f81d2…); use it for every new QA run. §5.1–5.2 (the tiling) remain open.\n")
edits.append((H, h_old, h_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "(other agents take over at the first real marine recipe).**"
m_new = m_old + (" **F88: the pre-flight checked (all confirmed); `c1_terrain_routing_qa_v4` INSTALLED (D37 fixed for new runs); D38 "
"(negative QA discharge over net-evaporating lakes) recorded for M-5.**")
edits.append((M, m_old, m_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor count {n} in {f}: {old[:60]!r}"
    texts[f] = t.replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
