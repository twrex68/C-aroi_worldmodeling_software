import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
H = "CEAROI_S12_HANDOFF_BATHYMETRY_MEDIUM_2026-10-01.md"
h_old = "is INSTALLED** (d96f81d2…); use it for every new QA run. §5.1–5.2 (the tiling) remain open.\n"
h_new = h_old + ("\n- **2026-10-02 08:1x — the agents stopped overnight on an API usage limit (not a run failure); resumed.** Base stitch b1: "
"steps A–D DONE (the master `rf1/world_master_20261001_b1_v1` + replay finished 21:31 on 1 Oct; the integrator checked G-D: 1,012 tiles, "
"land 154.00714563 M sq mi on-grid, grid area exact, replay all_equal 1,012). A fresh Sonnet runner resumes at step E (the 32k map) and F. "
"Agent N (`agent_N2/`, the LP fjord mouths + delta stitch) and Worker B1 (`worker_B2/`, T0, the reef widths, the fjord sill, tile engine v3) "
"resumed from their partial work. **If an agent dies on a usage limit again:** nothing is lost — rerun the same stage command (the chain "
"resumes), and resume a design agent from its workspace.\n")
edits.append((H, h_old, h_new))
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
a_old = "\n## 5. Successes"
a_new = ("\n**F89 — Base stitch b1: step D (the detailed master) DONE and checked; resumed after an overnight API stop (2026-10-02).** "
"The master (1,012 tiles, 6.0 GB) ran 19:45–20:52 and its separate-process replay 20:52–21:31 on 1 Oct, both exit 0. G-D by the "
"integrator: `land_Msqmi_ongrid` 154.00714563 (expected 154.0071 ± 0.1%); `grid_area_check` sum of tiles 1,381,942,758.8645 km² = the "
"band area; replay `all_equal` true over 1,012 tiles; no failed tile in the ledger. All three agents (the stitch runner and the two "
"design agents) then stopped on an API usage limit, so no run failed. On 2 Oct a fresh Sonnet runner resumes at step E, and the "
"two design agents resume from their workspaces.\n\n## 5. Successes")
edits.append((A, a_old, a_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor count {n} in {f}: {old[:60]!r}"
    texts[f] = t.replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
