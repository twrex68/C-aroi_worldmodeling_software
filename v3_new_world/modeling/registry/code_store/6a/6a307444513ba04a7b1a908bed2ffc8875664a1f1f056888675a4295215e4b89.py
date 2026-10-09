import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f78 = """**F78 — Stage H v4: the post-D chain runs on farhold_group; R111 is planned (Agent K, 2026-10-01). Checked and installed by
the integrator: every patcher's `--check` is identical; the files are in `scripts/`.**

- *Geometry.* The frame's refit record is a DATA generation, `c1_world_island_transform_v1` (b8d3516d…), written into
  `rf1/c1/refit_drymatched_20260918/farhold_group/`. Adapter v1 then equals v2's LatLonSheet bit-for-bit on all nine methods,
  and no producer needed a geometry version. `hill_cap_check_v5` (latlon `phys()`, plus a guard for a sheet with no hill
  cells).
- *L8.* `c1_world_island_l8_v1` (c215fd42…) writes the slug-keyed `rf1/l8_routing_20260924_v16_p2d_farhold_group/`, using
  v16's forcing arithmetic and the RT kernels on the seam-graded surface. The folder name "p2d" is a misnomer for this frame;
  the PROVENANCE names the producer.
- *The h13 / h14 stand-ins.* `l3_world_island_standins_v1` (654e14ee…) plus argument-taking versions:
  - plains v8: `--h13` / `--h14`;
  - integrity v5: `--h13`;
  - plates v5: `--h13`.

  Unset, each runs the old expression. This keeps the frozen v13/v14 generations unmodified.
- *Districts.* `l3_world_island_districts_v1` (77f79e9a…) writes the sparse `rf1/districts_20261001_v11` (invariants
  I1–I5). Loader v2 (by patcher) adds v11; glacial v4 and plains v8 import it.
- *Null proofs* (each on its tracked command line):

  | version | null run | result |
  |---|---|---|
  | loader v2 | eleven sheets × 2 purposes | 22 / 22 identical |
  | plates v5 | Alturasia c1 | byte-identical |
  | hill cap v5 | Alturasia c1 | identical |
  | integrity v5 | ET c2 | 6 outputs byte-identical |
  | glacial v4 | Polnaria v1 | byte-identical |
  | plains v8 | Polnaria v1 | byte-identical |

- *Field v2* (5e3e3636…). Field v1 left Titha's held summit / caldera and Mon Alar's gorge trunks unlabelled, so seam v4
  treated them as separate "plain" units. On the tracked Stage D that raised Titha's upper shield by up to +2,910 m with a
  58 km ramp, and dammed Mon Alar's side canyons into a 729 m / 646 km² closed basin. Field v2 gives those cells their
  island's type-4 upland label (still protected). After the fix:
  - interior ramps 19,333 → 0;
  - Stage D unaffected — it is bit-identical on the other four islands and on all water.
- *R111, planned* (layout v2 a5a3fcd6…, spec v2 159d447b…; plate `S12_world_islands_H/stageH_r111_plan_v4.png`).
  - Earth numbers, measured on ETOPO's Big Island:
    - the Mauna Loa SW / NE rifts stand 506–599 m above their flanks, 9–12 km wide;
    - Kīlauea's East Rift 208–305 m;
    - the Mauna Loa–Mauna Kea col 2,018 m, 0.50 of the lower summit, with the summits 40.5 km apart.
  - **The second shield:**
    - 106 km from the main summit on bearing 041.9° (the Farhold track: older up-track), at 7.225°S 13.967°E;
    - radius 50 km, summit 4,009 m, age factor 0.15, 14 summit cinder cones, no caldera;
    - **the col 2,024 m** (0.505 of the second summit), ridden by the NE rift.
  - **The rifts** (cones / pit craters in brackets):

    | rift | length | ridge | measured relief p50 / max |
    |---|---|---|---|
    | NE | 90 km | 250 m | 249 / 361 m (8 / 3) |
    | SW | 140 km, past the toe onto the hill ring (768 km²) | 300 m | 269 / 449 m (13 / 5) |
    | NW | 70 km | 150 m | 96 / 144 m (5 / 2) |

  - The 10 pit craters are held, closed, 34–130 m deep. The 6,500 m datum is still exactly one cell. Layout v2 on spec v1
    equals the tracked partition.
- *The post-D chain on the R111 plan* (scratch, full frame, Stage D 523 s) — every gate true except:
  - seam v4's `dry_or_null_bit_exact`, a definition artifact: R106-4's patches lower 116 cells on Titha's south tip, and land
    there twice (the layout's and seam v4's);
  - the hill cap, vacuous (no hill cells).

  Other results: L8 acyclic, mass closure 0; E 5 / 5; F 7 / 7; spike and collapse no change; integrity residuals = the 9 held
  pits + the caldera (71 km²); QA rivers-in-valleys 98.8%; final sea-cliff gate max 606 m.
- **Titha against the Big Island** (band RMS 2–6 / 6–15 / 15–40 km):

  | surface | band RMS (m) |
  |---|---|
  | main shield, final | 21 / 33 / 96 |
  | the Big Island core | 20 / 76 / 237 |
  | Mauna Loa | 17 / 68 / 252 |

  - The 2–6 km match comes from Stage E's glaciation: the snowline rule glaciates Titha above 3,800 m and carves 60 troughs
    and cirques to about 1,000 m, pockmarking the dome. → **ADQ-162**.
  - 6–15 km is about half of Earth and 15–40 km about 0.4 — one broad cone against five overlapping volcanoes. R111 adds only
    ~2 / 4 / 11 m.
  - The rifts at 150–300 m hardly read on the final plate. Mauna Loa's are twice that. → **ADQ-161**.
- *Stage H chain v2* (`c1_stageH_chain_v2.sh` 44864663…): the frame → outline v2 → layout v2 → field v2 → D v36 → transform →
  stand-ins → districts → seam v4 → L8 → E v4 → F v8 → spike → collapse → integrity v5 → QA v3 → plates v5 → review →
  hill cap v5 → the 1,100 m gate. It refuses if the slug-keyed districts / L8 generations exist from another surface.
- *Under check* (Agent K):
  - a straight NW–SE line, 40–60 km long, in the lower right of the Titha plates (at Stage D too);
  - the double R106-4 patches;
  - the zone 24 / 25 plate labels;
  - a process-limit slip (three short runs at five processes), reported by the agent.

"""
edits.append((A, "\n## 5. Successes", "\n" + f78 + "## 5. Successes"))
Q = "AUTHOR_DECISION_QUEUE.md"
q_old = "| ADQ-160 | **ANSWERED R111-1:"
q_new = ("| ADQ-161 | **Confirm Titha's R111 plan** (plate `S12_world_islands_H/stageH_r111_plan_v4.png`). The second shield sits 106 km NE of the main summit, up the Farhold track as Mauna Kea stands to Mauna Loa: summit 4,009 m, radius 50 km, older than the main shield. The ridgeline's col is 2,024 m (half the second summit, as on Hawaii). There are three rifts: NE 90 km (it rides the ridgeline), SW 140 km (past the shield's toe), NW 70 km, with ridges 150–300 m high, cone rows and pit craters. On the final surface the rifts barely read: Mauna Loa's rift ridges measure 500–600 m. | (a) confirm as drawn, with the rift ridges raised to Mauna Loa's ~500 m (the SW and NE; the NW ~300 m) so they read — *recommended*; (b) confirm exactly as drawn (150–300 m); (c) move or resize the second shield or the col (say how) | F78 |\n"
         "| ADQ-162 | **Glaciers on Titha's young shield.** Stage E's snowline rule (ADQ-83 a; R107-12 b \"ice and small cirques if the climate says so\") glaciates Titha above about 3,800 m on this climate, and carves 60 troughs and cirques down to about 1,000 m. The dome looks pockmarked (`stageH_final_titha_r111_v4.png`, right). For comparison, Mauna Kea's ice-age ice cap had its snowline near 3,800 m, but its glaciers reached only about 3,300–3,500 m. | (a) limit the ice on the young shields to the summit: cirques and short troughs ending no lower than ~3,000 m, with the main shield's flanks un-glaciated (a world-island Stage E version) — *recommended*; (b) keep the full glaciation as built | F78 |\n"
         + q_old)
edits.append((Q, q_old, q_new))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **1 Oct, R111 (ADQ-160): Titha gains"
h_new = ("     **1 Oct, afternoon: STAGE H v4 installed (F78): the post-D chain runs on farhold_group in scratch (geometry by the data generation\n"
"     `rf1/c1/refit_drymatched_20260918/farhold_group/`; L8; the h13/h14 stand-ins; districts v11 + loader v2; glacial v4, plains v8,\n"
"     integrity v5, plates v5, hill cap v5; field v2's seam-unit fix); `c1_stageH_chain_v2.sh` is the full Stage H chain. Batch 26\n"
"     (ADQ-161 the R111 plan; ADQ-162 the young shield's glaciation) gates the tracked run.**\n" + h_old)
edits.append((Hf, h_old, h_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "KG / KE / KT pending the rebuild (`20261001_r2`).**"
m_new = m_old + " **Stage H v4 installed (F78; chain `c1_stageH_chain_v2.sh`); batch 26 (ADQ-161, ADQ-162) gates its tracked run.**"
edits.append((M, m_old, m_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor not unique in {f}: {old[:60]!r}"
    texts[f] = t.replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
