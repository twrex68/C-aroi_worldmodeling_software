from pathlib import Path

p = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\AUTHOR_DECISION_QUEUE.md")
L = p.read_text(encoding="utf-8").split("\n")
i = next(k for k, l in enumerate(L) if l.startswith("| ~~ADQ-40~~ |"))
assert not any(l.startswith("| ADQ-41 |") for l in L)
new = [
    "| ADQ-41 | **L8 routing resolution** (dossier `CEAROI_L8_DOSSIER_2026-09-23.md` §4.1). (a) route on the NATIVE height sheets (valleys, rings, ports exist there; world-only islands + Titha on the stitch) — *recommended*; (b) a ~32 km world grid; (c) the 64 km stitch (cannot hold a valley). |",
    "| ADQ-42 | **L8 water balance / PET** (§4.2). (a) 16-phase snow + soil bucket, Priestley–Taylor PET from the model's own radiation, correct Fu (F12) as the annual Earth-anchored check — *recommended*; (b) annual correct Fu only, seasonal flow scaled from P phases. |",
    "| ADQ-43 | **Closed basins** (§4.3). (a) decided by water balance: a depression spills if catchment runoff exceeds evaporation from its lake at spill level, else endorheic; fraction is an OUTPUT (Earth ~25%, old canon 4.5% invalid); rulings' lakes/Riftlands protected, any unsustainable great lake flagged — *recommended*; (b) fill every depression except authored/canon-protected ones. |",
    "| ADQ-44 | **Carrand Sea outlet.** Canon (`CEAROI_L_P_HYDROLOGY_canon.md`): out \"only over the falls\" at 41.5–44.3°N / 51.9–53.1°E, fresh SW / brackish NE. The LP drainage graph has NO lake-1 → sea edge (inflow port only). (a) add the falls outlet as a REQUIRED edge — *recommended*; (b) the Carrand stays closed. |",
]
L[i + 1:i + 1] = new
p.write_text("\n".join(L), encoding="utf-8")
print("ADQ-41..44 queued")
