from pathlib import Path

ROOT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
q = ROOT / "AUTHOR_DECISION_QUEUE.md"
L = q.read_text(encoding="utf-8").split("\n")
res = {"41": "R74-1: NATIVE SHEETS", "42": "R74-2: 16-PHASE SNOW + SOIL BUCKET, Priestley–Taylor, Fu check",
       "43": "R74-3: BY WATER BALANCE (endorheic share an output)", "44": "R74-4: FALLS OUTLET ADDED (required edge)"}
for k, v in res.items():
    i = next(j for j, l in enumerate(L) if l.startswith(f"| ADQ-{k} |"))
    L[i] = L[i].replace(f"| ADQ-{k} | ", f"| ~~ADQ-{k}~~ | **RESOLVED — {v}** (author 2026-09-23, recommended option). *(original)* ", 1)
q.write_text("\n".join(L), encoding="utf-8")

s = ROOT / "CEAROI_S10_SESSION_RECORD_2026-09-22.md"
t = s.read_text(encoding="utf-8")
assert "entry 35" not in t
t = t.rstrip("\n") + "\n" + """- **Author, 2026-09-23 (entry 35):** answered ADQ-41…44 with every recommended option → **R74**:
  - native-sheet routing;
  - a 16-phase snow + soil bucket with Priestley–Taylor PET and the corrected Fu as the check;
  - closed basins by water balance;
  - the Carrand falls outlet added.

  Dossier: `CEAROI_L8_DOSSIER_2026-09-23.md`. The L8 build starts.
"""
s.write_text(t, encoding="utf-8")
print("queue + session record updated")
