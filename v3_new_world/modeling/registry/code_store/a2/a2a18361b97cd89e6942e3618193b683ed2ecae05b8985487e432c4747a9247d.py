from pathlib import Path
ROOT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
q = ROOT / "AUTHOR_DECISION_QUEUE.md"
L = q.read_text(encoding="utf-8").split("\n")
i = next(k for k, l in enumerate(L) if l.startswith("| ~~ADQ-44~~ |"))
assert not any("ADQ-45" in l for l in L)
L[i + 1:i + 1] = [
    "| ~~ADQ-45~~ | **RESOLVED — R75-2: CALIBRATE** the Priestley–Taylor coefficient (one lever) until the Earth anchor reaches runoff ratio ~0.35 (pilot anchor 0.246 vs obs 0.35–0.41). |",
    "| ~~ADQ-46~~ | **RESOLVED — R75-1: SEEDED MEANDER NOISE** on the routing copy only (comb rivers on the smooth L3 plains); approved heights untouched. |",
    "| ~~ADQ-47~~ | **RESOLVED — R75-3: ET lake 2 stays FRESHWATER**; its ~0.5 km³/yr supply gap is an author-sustained inflow (spring/aquifer), declared. |",
]
q.write_text("\n".join(L), encoding="utf-8")
s = ROOT / "CEAROI_S10_SESSION_RECORD_2026-09-22.md"
t = s.read_text(encoding="utf-8")
assert "entry 36" not in t
t = t.rstrip("\n") + "\n" + """- **Author, 2026-09-23 (entry 36):** on the L8 pilot plate, the author chose (→ **R75**):
  - seeded meander noise (ADQ-46);
  - calibrate evaporation to the anchor (ADQ-45);
  - keep ET lake 2 freshwater (ADQ-47);
  - keep the 100 km² pit floor.
"""
s.write_text(t, encoding="utf-8")
print("R75 recorded")
