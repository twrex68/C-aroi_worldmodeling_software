from pathlib import Path
ROOT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
(ROOT / "AUTHOR_RULINGS_2026-09-23_R80.md").write_text("""# Author rulings R80 (2026-09-23): Riftlands hydrology

**R80-1 (ADQ-50): Riftlands drainage.** The author, verbatim:

> *"the majority of the rivers and streams coming out of the surrounding mountains should route around the riftlands
> due to the rim around it, a few penetrate in stunning falls near areas where the rim is lower/eroded, these are also
> the usual locations where there are passes allowing descent and ascent into and out of the riftlands without climbing
> gear needed, within the riftlands their should be two aquifer systems, and underground river/lake systems each
> penetrated by one of the sil crater canyons."*

**R80-2 (ADQ-51): the aquifer windows.**
- **Primary windows:** Sil Eterna and Sil Noxa (answer: "Eterna + Noxa").
- **Secondary windows:** Sil Inferma and Sil Arctinis open into the same two systems (answer: "Secondary windows").
- **Pairing, by position:**
  - **west system:** Noxa + Inferma;
  - **centre-east system:** Eterna + Arctinis.

  The pairing is one parameter; the author may re-pair.

**Implementation** (`c1_l8_route_sheet_v12.py`, LP only):
- The rim is a DIVIDE. A 2-px wall just outside the rift interior is removed from both floods, so outside water routes
  AROUND the Riftlands.
- The rim's authored pass corridors (classes 7/9) touching the interior are the only openings, the FALLS. Their local
  catchments fall onto the floor. These are also the passes in and out without climbing gear.
- The interior drains only to the four crater windows, split between the two systems. Window terminals are aquifer
  export, reported per system, not salt basins.
- R15-6's earlier "pools into marsh or salt flats" is superseded for the Riftlands floor. Every floor pixel drains to an
  aquifer window.
""", encoding="utf-8")
q = ROOT / "AUTHOR_DECISION_QUEUE.md"
L = q.read_text(encoding="utf-8").split("\n")
i = next(k for k, l in enumerate(L) if l.startswith("| ~~ADQ-49~~ |"))
L[i + 1:i + 1] = ["| ~~ADQ-50~~ | **RESOLVED — R80-1: rim divide; a few falls at the rim passes; two aquifer systems, each penetrated by a "
                  "Sil crater canyon** (the author's specification, verbatim in R80). |",
                  "| ~~ADQ-51~~ | **RESOLVED — R80-2: Eterna + Noxa primary windows; Inferma and Arctinis secondary windows** "
                  "(pairing west Noxa+Inferma / centre-east Eterna+Arctinis). |"]
q.write_text("\n".join(L), encoding="utf-8")
s = ROOT / "CEAROI_S10_SESSION_RECORD_2026-09-22.md"
u = s.read_text(encoding="utf-8")
assert "entry 47" not in u
u = u.rstrip("\n") + """
- **Author, 2026-09-23 (entry 47):** the Riftlands hydrology specification (R80-1, verbatim in the ruling).
- **Entry 48:** "Eterna + Noxa", "Secondary windows" → R80-2.
- **Running log:**
  - LP L8 on driver v11 (`l8_routing_20260923_v11_r2_lp`): Carrand outflow 117,319 m³/s over the falls; one merged
    rift sink exported 1,796 km³/yr. That result led to ADQ-50.
  - Polnaria L8 (`..._v11_r3_polnaria`): P 208 mm/yr, runoff ratio 0.186, largest river 189 m³/s.
  - Driver v12 (R80) is running on LP.
"""
s.write_text(u, encoding="utf-8")
print("R80 recorded")
