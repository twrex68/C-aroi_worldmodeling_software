import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f60 = """**F60 — Driver v32 `--hill-headroom` (R106-1 / ADQ-135 a; Agent H, 2026-09-29 09:2x–11:2x; patcher
`_s12_patchers/make_mountain_lem_v32.py` sha256 42d5ca82…e12, installed `l3_mountain_lem_v32.py` sha256 21faad93…843f,
`--check` identical; notes `<scratchpad>/agent_H/NOTES.md`; plates `S12_hill_headroom_v32/`, 12). The integrator re-ran the
patcher check and read the proofs and plates (11:3x).**
- *The flag:* `--hill-headroom [SET]`, keys `margin, href, excl, sloc`; on every sheet (no cell-size gate), for every type-2
  group of the kinds "hill and valley" / "rolling": (1) the run uplift by v21's multiplier on the widened peak
  max(upl_peak, upl_mean + 150 m) (through `--upland-u-headroom`); (2) the group cells within 10 km of a lone stamp
  (cls 5) left out of every fit statistic (the field carries no raised-surrounding mask, so the distance rule alone; the
  mask is taken from the full-sheet partition padded around a window, so a window sees the sheet's mask); (3) one fit
  per hill-kind group regardless of r_g — the shaped lift λ, then the symmetric scale s = min(1, 1 / e99′) about the mean
  on the widened margin, no adj passes, the knee at tm + 1.4 × margin′, the ceiling lifted to it; the case's part 2
  disabled for the hill kinds when both flags are on (reported). The tile signature gains `|hh32:…` only on tiles whose
  bbox holds a hill-kind cell whose multiplier changed (Kal Torith: 6 of 34 tiles re-run, incl. the group tile;
  Sironia: 2 of 3 — the driver's own planning code, nothing grown). Off = v31 bit-exact.
- *Null proofs (arrays byte-for-byte):* KT-1 W2 off fresh = v31 fresh (incl. the report and signatures); the range-only
  Kal Torith window W1 on = off (fresh), on resumed from the off tiles "0 of 1 to run" = fresh; ET window [5017 3731]
  on = off; ET's ET-3 window (a bound region that is not a hill kind) on = off.
- *Results, plain 5-cell relief p50 (m; the Allegheny Plateau at the same cells in brackets):* KT-1 W2 v31 33 → v32
  44 (`sloc=30` 50; `margin=200;sloc=30` 70) [84]; the KT-1 lone-dome window 157 (v31, the pinned dome) → 90 (101 /
  109) [84]; SI-2a W_a 19 → 8 (9) [73] (a boxed window, almost all domain: uncarved by the model); SI-2a W_b (the
  rollout's pinned dome, lone 15) 58 → 32 (37 / 43) [73]; UA-4 5 → 106 (111 / 163) [117]; KE-2 34 → 42 (61 / 90)
  [109]. Everywhere: the mean on the kept cells within 0.06% (all cells within 0.6%; the dome window −1.0%), ≤ 0.14%
  within 5 m of the cap, nothing pinned, coherence 0.20–0.32 (the region's own cells), no seam at the excluded cells.
  **D33 on the full sheet: the v32 fit applied to the v31 rollout's raw SI-2a drops the pinned share 20.6% → 0.05%.**
  Closed depressions: UA-4 7.8 → 26.8% of cells (its raw model 16.8%), KT-1 14.1 → 5.3%.
- *Why the 60–100 m target is reached only on UA-4 (the agent's structural findings, checked):* (i) with the model
  overshooting the margin, the final relief ≈ margin × (the model's p50 relief ÷ its p99 excess), and the model's
  textures give 0.18–0.3, so 150 m lands at 30–55 m whatever the uplift; (ii) one s per group is set by the group's
  worst sub-area (SI-2a: a contact strip against a neighbouring stamp; KT-1: the lone dome; KE-2: the λ-lift's tail) —
  fitting W2 and the dome together drops W2 from 44 to 30 m, which `sloc=30` (a LOCAL s per 30 km block, λ and s
  solved alternately, the mean exact) repairs to 51 m; (iii) no single uplift reference fits every sheet (UA-4 wants
  ≥ 1,100, KE-2's boxed window ≤ 550, KT-1 has λ ≈ 0); (iv) `margin=200` brings KT-1 / KE-2 into the band but pushes
  UA-4 to 163 m; (v) on the fine cells (SI-2a) the model's relief sits at long wavelengths (5-cell ÷ 9-km relief 0.28
  against Earth's 0.40) — a model limit; (vi) where s ≈ 0.3 the ruled mean field's own texture (the record's stamps and
  Stage C's grid) shows through at ~70% (v31 too).
- **The integrator's pick: `--hill-headroom "margin=150;sloc=30"`** — the ruling's margin with the local scale (the
  structural fix: a window predicts its sheet, a dome no longer flattens the rest of its region): KT-1 50 m / 115 m at
  9 km, KE-2 61, UA-4 111, SI-2a 37 (its fine-cell limit stands). `margin=200;sloc=30` (KT-1 70, KE-2 90, UA-4 163) is the
  author's option if the hills should read stronger. On the plates v32's hill country is dendritic at native cells
  (UA-4 beside the Allegheny reference; KT-1's texture a valley network at low amplitude); v31's hummocks are gone.
- *Limits:* the closed-depression share rises on UA-4 (the integrity pass fills / breaches; recorded per sheet); the
  windows understate full-sheet flattening without `sloc`; the SI-2a fine-cell relief stays under the band.

"""
edits.append((A, "\n## 5. Successes", "\n" + f60 + "## 5. Successes"))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **THE ORDER FROM HERE (R106-3):** Maris finishes on v31"
h_new = ("     **v32 DELIVERED and CHECKED 11:3x (audit F60; `l3_mountain_lem_v32.py` sha256 21faad93…843f; nulls bit-exact incl. the\n"
"     range-only resume proof): the pick for the rollout and the refits is `--hill-headroom \"margin=150;sloc=30\"` (KT-1 50 m,\n"
"     KE-2 61, UA-4 111, SI-2a 37 at 5 cells; nothing pinned; the D33 share 20.6% → 0.05%); `margin=200;sloc=30` is the\n"
"     author's stronger option. The seam producer (Agent I) is still building.**\n" + h_old)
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
