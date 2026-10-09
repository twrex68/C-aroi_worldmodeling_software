from pathlib import Path
ROOT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
(ROOT / "AUTHOR_RULINGS_2026-09-23_R79.md").write_text("""# Author rulings R79 (2026-09-23): deficit lakes → climate flag; the L4–L8 iteration

**R79-1 (ADQ-49): FLAG THE CLIMATE for the 18 deficit great lakes; do not change the lakes.**

The author chose *"Flag the climate instead"*, then added: *"we were always going to do a re-run of l4-8 at
least twice for convergence, feedback, and tuning"*.

The lakes are ruled interior freshwater (R12). In pass 1 their catchments supply only 19–97% of their
open-water evaporation (L8 stage 1, `l8_stage1_summary_20260923_v1`):
- Arisca-Ulthwain: 5 lakes;
- Karas Guran: 5 lakes;
- Alturasia: 5 lakes;
- Kethara: lake 2;
- Maris: lake 1.

This is a **§2c habitability drift flag**. The drawn great lakes imply wetter interiors than L6 pass 1 gives.

**How it is handled:**
- L8 pass 1 keeps them as forced-spill lakes with zero outflow and the deficit flagged.
- It does not relabel them saline, shrink them, or add fiat inflow.

**R79-2: L4–L8 runs at least twice more** (convergence, feedback, tuning). The deficit lakes are an explicit
**feedback target** for the next climate pass, for example:
- great-lake evaporation as a moisture source and the lake-effect recycling in L6;
- the interior moisture budget;
- lake-surface temperature and albedo;
- any habitability bias the author approves.

Pass 1 of L8 completes on all sheets first, so the next climate pass sees the whole hydrology.
""", encoding="utf-8")
r = ROOT / "AUTHOR_RULINGS_2026-09-23_R78.md"
t = r.read_text(encoding="utf-8")
assert "l3_rift_organic_v6" not in t
t = t.rstrip("\n") + """
| `l3_rift_organic_v5.py` (terrain-fitted band, retreat from mountains, flat spectrum) | heights_v16_20260923_v5, partition v9, canyon v6 | the author on the v4 plate: *"rougher ... especially in north west quadrant"*; mid-build: *"crater rim should deform away from mountains"*. Its first six attempts stopped at the new mountain assertion (band minimum 25 px) and wrote nothing. The successful run was a spiky sunburst (perimeter ×1.9, radial streaks). **Rejected** |
| **`l3_rift_organic_v6.py`** (natural spectrum 0.55, octaves 650…24 px, AMP 10%, NW ×1.6 on 40–120 px) | **heights_v16_20260923_v6, partition_20260923_v10, lp_rift_canyon_20260923_v7** | radius std 2.59 → **5.85%**, perimeter 2,629 → 2,963 px, **floor area −0.62%**, rift class −0.14%. The NW is the roughest, and the rim retreats from the northern range. Every mountain pixel, the Sil craters and everything outside the band are bit-identical. **Candidate** |
"""
r.write_text(t, encoding="utf-8")
q = ROOT / "AUTHOR_DECISION_QUEUE.md"
L = q.read_text(encoding="utf-8").split("\n")
i = next(k for k, l in enumerate(L) if l.startswith("| ADQ-48 |"))
L[i] = L[i].replace("| ADQ-48 | ", "| ~~ADQ-48~~ | **RESOLVED — R77-1: the natural spill 62.5°N 73.4°E (author: marking correct).** *(original)* ", 1)
L.insert(i + 1, "| ~~ADQ-49~~ | **RESOLVED — R79: FLAG THE CLIMATE** for the 18 deficit great lakes (Arisca 5, Karas Guran 5, Alturasia 5, "
                "Kethara 1, Maris 1). This is a §2c drift flag and a feedback target for the next L4–L8 pass (the author: at least two more "
                "passes for convergence, feedback and tuning). The lakes are unchanged in L8 pass 1. |")
q.write_text("\n".join(L), encoding="utf-8")
s = ROOT / "CEAROI_S10_SESSION_RECORD_2026-09-22.md"
u = s.read_text(encoding="utf-8")
assert "entry 42" not in u
u = u.rstrip("\n") + """
- **Author, 2026-09-23 (entry 42):** on the rim v4 plate, *"rougher, allow it to deform from a circle slightly more. stronger
  fine-scale bays and promontories (still within the 5% size cap). especially in north west quadrant"*.
- **Entry 43:** on ADQ-49, *"Flag the climate instead"* → **R79**.
- **Entry 44:** *"we were always going to do a re-run of l4-8 at least twice for convergence, feedback, and tuning"* → R79-2.
- **Entry 45:** *"crater rim should deform away from mountains"*.
- **Running log:** rim builds v5 (spiky, rejected) and **v6 (candidate: radius std 5.85%, area −0.62%)**.
"""
s.write_text(u, encoding="utf-8")
print("R79 + records written")
