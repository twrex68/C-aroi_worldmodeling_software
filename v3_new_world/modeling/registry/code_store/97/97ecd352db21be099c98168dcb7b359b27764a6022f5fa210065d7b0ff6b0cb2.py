from pathlib import Path
ROOT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
q = ROOT / "AUTHOR_DECISION_QUEUE.md"
L = q.read_text(encoding="utf-8").split("\n")
i = next(k for k, l in enumerate(L) if l.startswith("| ~~ADQ-47~~ |"))
assert not any(l.startswith("| ADQ-48 |") for l in L)
L.insert(i + 1, "| ADQ-48 | **Carrand falls location — AUTHOR TO MARK.** Canon's box (41.5–44.3°N, 51.9–53.1°E) lies in 4.1–6.9 km "
             "mountains on the new LP sheet, ~800 km from the lake (old-map coordinates). Natural lowest spill: 62.5°N 73.4°E "
             "(88 m sill, 3.5 m above the lake, ~9 km falls to sea). Locator plate: `Review/overlays and ai output/"
             "ADQ-48_lp_carrand_falls_locator.png`. LP L8 (stage 2) waits for the mark. |")
q.write_text("\n".join(L), encoding="utf-8")
s = ROOT / "CEAROI_S10_SESSION_RECORD_2026-09-22.md"
u = s.read_text(encoding="utf-8")
assert "entry 38" not in u
u = u.rstrip("\n") + """
- **Author, 2026-09-23 (entry 38):** *"for now this is fine, if this pattern creates large numbers of large volume
  salt basins we will revisit that specific aspect. lets proceed"* → **R76**.
  - The p8 method is approved, with salt basins on the watch list; staged rollout.
  - Stage 1 launched on eight sheets.
- **Author, 2026-09-23 (entry 39):** the canon Carrand falls box now lies in high mountains; the author chose
  *"I'll mark the location"* → **ADQ-48 open**.
  - Locator plate sent.
  - LP waits for the mark.
"""
s.write_text(u, encoding="utf-8")
print("ADQ-48 queued; entries 38-39 logged")
