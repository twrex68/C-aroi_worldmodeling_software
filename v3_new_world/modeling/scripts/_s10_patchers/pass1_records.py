from pathlib import Path
ROOT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
r = ROOT / "AUTHOR_RULINGS_2026-09-23_R80.md"
t = r.read_text(encoding="utf-8")
assert "R80-3" not in t
t = t.rstrip("\n") + """

**R80-3 (ADQ-52): falls sites and size.** No authored pass touches the rim, so candidates were computed from the low
rim saddles (`l8_rift_falls_candidates_20260923_v1`, numbered plate).
- **Sites chosen by the author:** 1 (WSW, crest 358 m), 2 (W, 542 m) and the eastern pair 4/5, taken at site 4
  (E, 619 m).
- **Size:** "Capture a river".
- **Implementation:** driver v15.
  - Each falls captures a distinct nearby river at a point ≥ 20 m above its saddle.
  - A least-cost course is burned in the routing copy, and the capture is binding.
- **Result:**
  - E 2,598 m³/s (~995 m drop);
  - W 394 m³/s (~918 m);
  - WSW 117 m³/s (~734 m).
- These three saddles are also the Riftlands' descent passes (no climbing gear).
"""
r.write_text(t, encoding="utf-8")
m = ROOT / "CEAROI_CURRENT_STATE_MANIFEST.md"
u = m.read_text(encoding="utf-8")
a = "| next | S10 step 10 (L8 hydrology); consolidation M2 (contracts/parameters; route the four direct-path reads through the loader) |"
assert a in u
u = u.replace(a, """| **L8 hydrology (pass 1 DONE, derivation 43)** | summary `rf1/l8_pass1_summary_20260923_v1/SUMMARY.md`: 11 sheets + islands. **Endorheic 9.1%**; mass balance closes; acyclic. Generations: stage-1 `l8_routing_20260923_v8_r1_<slug>`, ET `v8_p8`, **LP `v15_r7_lp`** (authored Riftlands rim R78-2 = heights `heights_v16_20260923_v12`; Carrand falls R77-1; R80 Riftlands: divide, 3 captured falls, 2 aquifer systems), Polnaria `v11_r3_polnaria`, islands `l8_world_islands_20260923_v1`. Forcing: stage A `l8_water_balance_20260923_v2_a2` (α 1.26). Geometry/paths: `cearoi_sheet_geom_v2` |
| next | **L4–L8 pass 2** (R79-2: ≥ 2 more passes for convergence/feedback/tuning). Targets: the 19 deficit great lakes (R79-1 + LP lake 4), lake storage routing, Riftlands floor meander, Titha regional tier, the Earth-anchor gap. Then L9. Consolidation M2 is still open |""")
m.write_text(u, encoding="utf-8")
s = ROOT / "CEAROI_S10_SESSION_RECORD_2026-09-22.md"
v = s.read_text(encoding="utf-8")
assert "entry 49" not in v
v = v.rstrip("\n") + """
- **Author, 2026-09-23 (entry 49):** falls sites "1, 2, 4/5" and "Capture a river" → R80-3.
- **Running log:**
  - LP drivers v12 → v15: the divide, the falls capture made binding, distinct rivers.
  - LP `v15_r7_lp`: falls 2,598 / 394 / 117 m³/s; aquifers west 191.9 and centre-east 295.3 km³/yr.
  - World-only islands + Titha done (Titha largest river ~5,900 m³/s).
  - **L8 pass 1 COMPLETE:** endorheic 9.1%; 104 terminal basins ≥ 1 km³/yr; largest 172 km³/yr (ET eastern
    lowland). Derivation 43.
"""
s.write_text(v, encoding="utf-8")
print("records updated")
