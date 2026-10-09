import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
R = """# Author ruling R124 (2026-10-02): the interior extent; one Alturasia basin left low

Recorded by the integrator. Chain: … R122 → R123 → **R124**.

> *".45 mf threshold accepted for Altrueasia, .35 for ela tarem and LP. On altrueasia there is one basin I want to leave low, the large one
> circled in orange in a modified plate alturasia_interior_overview_v1_corrected basin.png in the cearoi reference images folder"*

## R124-1 — the interior extent (the R121-2 "inside the mountains")

The mountain-share rule decides it: land with at least the threshold share of mountain within 30 km. The thresholds are:

| sheet | threshold |
|---|---|
| Alturasia | 0.45 |
| Ela Tarëm | 0.35 |
| LP | 0.35 |

*(impl)*
- The other sheets keep the 0.45 default. Their overview plates showed it, and the author did not object.
- This SUPERSEDES the integrator's R123-4 note that called for a topological redefinition: the author accepted the extent as shown.
- At 0.35 the extent includes broad rings around the mountain clusters. The lift there must blend into the mountains as raised foothill
  plains, not terraces (F103).

## R124-2 — one Alturasia basin stays LOW

The large western lowland basin, circled in orange on `Review/Cearoi reference images/alturasia_interior_overview_v1_corrected basin.png`,
is exempt from the floor raise.

*(impl)*
- The outline is being mapped to a native mask (`<scratchpad>/worker_ALTB/`). It comes to the author on a confirmation plate.
- If the basin is closed, it is Alturasia's one allowed endorheic basin (R117-9). Its inflow must balance its evaporation, so that no
  excessive salt lake forms. Its water balance is reported.
"""
wr("AUTHOR_RULINGS_2026-10-02_R124.md", R)
h = "CEAROI_S12_HANDOFF_BATHYMETRY_MEDIUM_2026-10-01.md"; t = rd(h).rstrip("\n")
t += ("\n- **2026-10-02 — R124:** the interior extent is the mountain-share rule at 0.45 on Alturasia and the other sheets, and 0.35 on Ela Tarëm "
      "and LP. This supersedes the R123-4 redefinition note; Builder C2 was told. One Alturasia basin stays low: the author's orange circle, "
      "being mapped to a native mask by a Sonnet 5 agent in `<scratchpad>/worker_ALTB/`.\n")
wr(h, t + "\n")
m = "CEAROI_CURRENT_STATE_MANIFEST.md"; t = rd(m)
old = "C1 and the Sonnet builds queued.**"
assert t.count(old) == 1
wr(m, t.replace(old, old + " **R124: interior extent mf 0.45 (Alturasia + others) / 0.35 (ET, LP); one Alturasia basin left low.**", 1))
print("ok")
