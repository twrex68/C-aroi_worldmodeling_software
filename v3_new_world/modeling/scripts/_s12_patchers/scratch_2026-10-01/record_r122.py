import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
R = """# Author rulings R122 (2026-10-02): the fjord districts confirmed; the comb oddities chosen

Recorded by the integrator. Chain: … R120 → R121 → **R122**.

## R122-1 — the fjord districts (ADQ-194): **(a)**
> *"on ADQ 194 option A"*

The extraction of the author's circles (`<scratchpad>/worker_FDX/fjord_districts_v1.npz`, sha 8e5e2e3a…, and `.json` 5ef7e605…) is right.
These nine districts are THE fjord country:

| district | land (M km²) |
|---|---|
| ARISCA_ULTHWAIN-FD-1 | 4.56 |
| ELA_TAREM-FD-1 | 1.13 |
| KAL_TORITH-FD-1 | 0.99 |
| KETHARA-FD-1 | 4.45 |
| LP-FD-1 | 8.39 |
| MARIS-FD-1 | 0.54 |
| SIRONIA-FD-1 / 2 / 3 | 0.37 together |

The old fjord regions outside them are RETIRED. Those are:
- two of Arisca-Ulthwain's three old inland regions;
- LP's eastern island-cluster region (0.74 M km²);
- a 0.04 M km² Kethara patch.

*(impl)* The masks are installed as a tracked generation, `rf1/fjord_districts_<date>_v1`, through a small copy-and-provenance step before any
terrain uses them. They replace the `fjord_regions_*` generations as the fjord-country input to:
- the full district treatment (R121-4);
- LP-level fjord detail (R117-10);
- the fjord carving (R117-1, at the R120-1 scale);
- the exemptions from the interior-floor rule (R121-2).

## R122-2 — the comb oddities (ADQ-195): **(c)**
> *"ADQ-195 c"*

Two small comb patches stay as geological oddities: **Kal Torith plains** (native cy1536, cx1216) and **Maris plains A** (cy6720, cx2960).
Each is at most about 1,500 km². Every other artificial comb is repaired.

*(impl)* Both are registered as exceptions EXC-COMB-1 and EXC-COMB-2, each with coordinates, area, geology, image and patch mask, in the comb
repair's exception registry. They are excluded from every comb repair, and their extents are frozen at the pilot scale.
"""
wr("AUTHOR_RULINGS_2026-10-02_R122.md", R)
q = "AUTHOR_DECISION_QUEUE.md"; t = rd(q)
for anchor, note in [
    ("### S12, batch 35 (2026-10-02, COMB ODDITIES", "### S12, batch 35 — **ANSWERED 2026-10-02: R122-2 (c) — keep Kal Torith plains and Maris plains A.** The original batch:\n"),
    ("### S12, batch 34 (2026-10-02, YOUR FJORD DISTRICTS AS READ", "### S12, batch 34 — **ANSWERED 2026-10-02: R122-1 (a) — the extraction is right; the old regions outside are retired.** The original batch:\n"),
]:
    assert t.count(anchor) == 1, anchor
    t = t.replace(anchor, note + anchor, 1)
wr(q, t)
h = "CEAROI_S12_HANDOFF_BATHYMETRY_MEDIUM_2026-10-01.md"; t = rd(h).rstrip("\n")
t += ("\n- **2026-10-02 — R122:** the fjord districts are confirmed (nine; old regions outside them retired) and the comb oddities chosen "
      "(Kal Torith plains, Maris plains A). Worker B's comb design is F101; the mountain-interiors design (Worker MI) is still running. Next "
      "comes ONE combined build-and-rollout plan (combs + interiors + district treatment + the D-infinity engine), with per-tile hours and the "
      "model for each build piece.\n")
wr(h, t + "\n")
m = "CEAROI_CURRENT_STATE_MANIFEST.md"; t = rd(m)
old = "one combined climate pass later.**"
assert t.count(old) == 1
wr(m, t.replace(old, old + " **R122: fjord districts confirmed (`worker_FDX/fjord_districts_v1.npz`, to be tracked); comb oddities = Kal Torith plains + Maris plains A.**", 1))
print("ok")
