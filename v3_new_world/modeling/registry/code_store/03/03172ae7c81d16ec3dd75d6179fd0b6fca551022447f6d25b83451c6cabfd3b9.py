from pathlib import Path
ROOT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
r = ROOT / "AUTHOR_RULINGS_2026-09-23_R75.md"
t = r.read_text(encoding="utf-8")
assert "R75-5" not in t
t = t.rstrip("\n") + """

**R75-5 (the author, on the p6 plate): mountain valleys are BREACHED, not filled.** Verbatim: *"dont
fill mountain valleys with water, they should have some rivers, streams, and lakes, almost all of which
should have drainage paths through passes and down slopes. You've filled every mountain valley because
the scale of terrain is incorrectly reading them as closed since pixel resolution is still multiple
kilometers."*

Implementation (`c1_l8_route_sheet_v7` → **`v8`**):

- **Which depressions are breached.** A significant depression is breached when any of these holds:
  - its 2-px rim is at least 50% mountain classes (range, lone, hill, passes, valley; NOT rift);
  - its floor is at least 50% mountain classes;
  - its surroundings within 10 km are at least 25% mountain classes (v8).
- **What breaching means.**
  - The valley drains through its lowest pass: a forced through-flow, never endorheic.
  - Only a small valley lake (the floor plus 20 m) holds water.
- **What is unchanged.**
  - Lowland basins with plains floors and plains surroundings are still judged by water balance
    (R74-3).
  - Ruled lakes and the Riftlands (R15-6) keep their rules.
- **Ela Tarëm p8 results.**
  - 1,047 valleys breached; 26,855 valley-lake px.
  - Endorheic share 17.9% → 13.4%.
  - Terminal-lake px 201,884 → 75,618.
"""
r.write_text(t, encoding="utf-8")
s = ROOT / "CEAROI_S10_SESSION_RECORD_2026-09-22.md"
u = s.read_text(encoding="utf-8")
assert "entry 37" not in u
u = u.rstrip("\n") + """
- **Author, 2026-09-23 (entry 37), on the p6 plate:** *"dont fill mountain valleys with water ... almost all
  of which should have drainage paths through passes and down slopes ... pixel resolution is still
  multiple kilometers"* → **R75-5**.
  - Driver v7 (rim/floor test) and v8 (10-km surroundings test).
  - Pilot p8: 1,047 valleys breached; endorheic share 13.4%.
  - The arid-lowland terminal lake along the eastern range (a plains-floored basin) is left to the
    water balance.
  - Plate sent.
"""
s.write_text(u, encoding="utf-8")
print("R75-5 recorded")
