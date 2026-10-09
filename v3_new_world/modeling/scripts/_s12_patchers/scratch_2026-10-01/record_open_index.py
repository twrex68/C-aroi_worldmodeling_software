import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
Q = "AUTHOR_DECISION_QUEUE.md"
t = rd(Q)
old = "## Open\n\n| ID | question | status | delivery |"
assert t.count(old) == 1
idx = """## OPEN-ITEMS INDEX (2026-10-02, integrator; every ADQ checked against the rulings R1–R116)

Read this first. The detailed rows are in the batches below.

**A. Blocking current work**

| ID | what | recommended | what waits on it |
|---|---|---|---|
| ADQ-183 | LP fjord-mouth width | (a) 4 km | base stitch b2 (the bathymetry's base) |
| ADQ-184 | FJ2's crossing site | (a) the shortest, as built | b2 |
| ADQ-188 | the northern sea-wall zone under the trench rebuild | (a) the rebuild applies; the crest and 56°N mouths are kept exactly | the tracked trench rebuild (T0) |
| ADQ-189 | where ordinary trenches stop | (a) the 700 km facing-water rule, for B3 and B7 | T0 |
| ADQ-187 | permission to download about 430 MB of ETOPO reference windows | (a) yes | the marine calibration (B-3) |
| ADQ-185 | the reef-width model (floors 0.3 / 1.5 / 3 km) | (a) as proposed | reef building (B-4 / B-5) |
| ADQ-186 | fjord-mouth sill depth | (a) 170 m | the fjord-sill contract (B-4) |

**B. Built defaults awaiting confirmation** (the rolled sheets already carry option (a); nothing waits)

| ID | what | as built |
|---|---|---|
| ADQ-102 | authored passes inside the raised uplands | (a) cols on the plateau |
| ADQ-103 | R94 average and heights | (a) measured after the carving |
| ADQ-104 | fjord-upland dissection | (a) 35 Myr |
| ADQ-105 | the Riftlands' closed sub-basins | (a) they drain underground |
| ADQ-108 | authored islands | (a) as built; LP-ISL-003/004 checked at the plates |
| ADQ-109 / D29 | drainage-integrity limits | (a) as built, with the remaining basins listed |
| ADQ-133 | Kethara's fjord detail | (a) G5; J1 still on offer |

**C. Post-rollout fixes still open** (non-blocking; they could join the medium update)

| ID | what | recommended |
|---|---|---|
| ADQ-132 / 134 | unproven passes on LP / Kal Torith / Arisca-Ulthwain, and Kal Torith's capped ranges | (a) targeted refit plus the far-side ramp |
| ADQ-136 | Kal Torith's fjord strip falls short of Norway | (a) a half-width profile refit |
| ADQ-137 + D34 | range fronts under the seam rule; Polnaria's range circles read as margin | (a) fronts exempt |
| ADQ-138 | small plateaus lose their top under the seam grade | (b) a plateau-core guard, or (a) accept |

**D. Overtaken:** ADQ-107 (the R97 super-river picks). The medium update derives every river from the terrain and verifies ET ≥ 1,
KG ≥ 2 and LP ≥ 1 (M-5). Recommended: close it as superseded.

**E. Deferred to later phases** (no action now)

| ID | what | when |
|---|---|---|
| ADQ-26 | the northern-sill dimensions | the sea/climate runs (with the pending coupled replay, R115-1) |
| ADQ-67…69 | wind repairs and pass 3 | the same climate step |
| ADQ-56 | L9 | the L9 phase |
| ADQ-58 / 59 | globe routes and scope | the globe phase |
| ADQ-6 | the remaining gazetteer labels | the author's pace |
| ADQ-32 | confirm ARC-02 = Sana Ger | the author's pace |
| ADQ-8 | | parked |

ADQ-31 (W-ISL-03/04) was answered by R107-1 (ADQ-139: one island).

"""
wr(Q, t.replace(old, idx + old, 1)); print("ok")
