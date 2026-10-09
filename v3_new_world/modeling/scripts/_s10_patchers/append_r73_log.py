from pathlib import Path

p = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\CEAROI_S10_SESSION_RECORD_2026-09-22.md")
s = p.read_text(encoding="utf-8")
assert "entry 33" not in s
s = s.rstrip("\n") + "\n" + """- **Author, 2026-09-23 (entry 33):** *"make sure all of this is being saved as rerunnable code,
  models, seeds, data, scripts, etc. Make sure all data we produce for this project is saved and
  tracked by generation and what drove its creation in the meta data."* → **R73-1 (standing)**.
  - Built `cearoi_provenance_v1`, `c1_tracked_run_v1` (PROVENANCE.json + RUN_LEDGER) and
    `c1_generation_registry_v1..v4`.
  - Registry `GENERATION_REGISTRY_20260923_v3`: 10,110 files hashed, 1,985 code versions stored,
    518 generations; lineage heights → stitch → climate.
  - Errata E001/E002: stale producer strings in L7 v3 and L6 v7.
  - Master prompt §3d added. Derivation 41.
  - The host now crashes plain Python (1/8 stress).
- **Author, 2026-09-23 (entry 34):** *"after this move on to layer 8"* → S10 step 10, L8 hydrology.
"""
p.write_text(s, encoding="utf-8")
print("entries 33-34 appended")
