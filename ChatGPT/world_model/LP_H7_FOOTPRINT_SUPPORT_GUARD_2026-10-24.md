# H7 saved-window footprint guard — 24 October 2026 MDT

**Author reply, verbatim:** “Add guard now (Recommended).” This is the second priced §2.5 correction in the bounded H7 morphology cycle, prompted by the exact Carry lone crossing the five-step window boundary. The earlier [exterior-collar repair](LP_H7_CLIPPING_REPAIR_2026-10-24.md) remains intact.

The same-line [H7 v4 assessor](../../v3_new_world/modeling/scripts/c1_s13_lone_h7_v4.py) is generated from SHA-pinned v3 by [its patcher](../../v3_new_world/modeling/scripts/_s12_patchers/make_lone_h7_v4.py). For **every** saved class-5 component, including those outside the selected morphology subset, v4 records whether its bounding box touches a saved-window edge. A non-speck edge-touching component forces `shape_status: hold`, even if the inherited local depth screen says `screen_clear`. Selected edge-touching components retain their local numerical depression inventory but have `morphology_status: measured_window_partial`; `footprint_support` gives the touched edge and local cell count. This is a conservative support guard, not a full-source component reconstruction. It changes no H13 profile calculation, v50 depth algorithm, Stage D solver or terrain array.

## Bounded results

| Saved result | Local H7 v4 outcome | Support finding |
|---|---|---|
| [Exact Carry group-53 five-step report](evidence/LP_H7_20261024/exact_carry_g53_five_h7_morphology_v3/report.json) | `hold`, 1/1 local lones; H7 acceptance still `not_assessed` | Lone 1 touches **left** edge; `footprint_support: window_clipped`; the exterior 20 km profile is also clipped. Its local 206.234 m footprint depth is retained as a saved-window observation only. |
| [Older downstream LP four-site report](evidence/LP_H7_20261024/older_lp_selected_h7_morphology_v3/report.json) | `hold`, 101/252 unresolved on the inherited depth screen; four selected morphology sites | Zero non-speck footprints touch the full-sheet boundary; the selected numerical measurements are unchanged. |

The [v3/v4 parity fixture](../../v3_new_world/modeling/scripts/test_c1_s13_lone_h7_v4.py) passed on both reports: all input hashes, 252 older identities, local Carry identity, screen counts, depth measurements, exterior profiles and helper hash stayed fixed. Only source-support metadata, the Carry partial-status wording and the new gate semantics were added. Its synthetic test made a locally clear lone touch a window edge: the inherited parent screen returned `screen_clear` and v4 returned `hold`. V3 reports are retained as superseded evidence.

The separate read-only source check in the [exterior repair record](LP_H7_CLIPPING_REPAIR_2026-10-24.md) found **5,058** connected class-5 cells in the full source and only **3,144** in the five-step saved window. V4 therefore does not claim the 206.234 m local depth describes the missing 1,914 cells. A full-lone H7 decision needs a wider exact Carry source and terrain result, with an explicit source-ownership check and separate OL-2/§3 launch gates. The proposed H13 30 m/one-octant Boolean is still unqualified as an H7 artificial-moat test; no 600-step or full LP run follows from this guard.

**§7 wall-clock spent:** the approved follow-up began 24 October 2026 about 18:32 MDT and ended about 18:34 MDT, roughly two minutes.

**§7 compute and disk consumed:** v4 Carry report 1.62 s, older report 3.34 s, two synthetic/parity checks about 1.2 s each; two new JSON reports about 123 KB; no terrain compute.

**§7 files added:** v4 patcher, assessor, parity fixture, two superseding diagnostic JSONs and this record; the decision queue and operating law were updated. Earlier code and reports remain preserved.

**§7 product value:** a bounded terrain window cannot now yield a false full-lone H7 clear result when its class footprint is incomplete.
