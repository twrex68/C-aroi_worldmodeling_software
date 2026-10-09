import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f91 = """**F91 — Worker B1 (in `worker_B2/`), design items 1–5 DONE (2026-10-02): the T0 trench producer, the reef-width model, the
fjord-sill contract and tile engine v3, with its pre-flight runbook v2. Smoke only. Plates are in
`Review/overlays and ai output/S12_bathymetry_T0_reefs/`.**
- **T0, bed v9** (`install/c1_bathymetry_stageb_v9.py` d605fc21…, `cearoi_trench_r115_v1.py` 915d5a28…, patcher 916f6ca4…;
  runbook `RUNBOOK_trench_T0_v1.md` 88ea5d3f…; 7 pins OK):
  - R0 equals v7 bit for bit (T12). R1–R3 pass every gate, and the R3 replay is EQUAL.
  - The three deepest points are exact, one cell each: B3W −12,000 m at (31.6°N, 236.8°E), B5 −11,800 m, B10 −11,500 m.
  - The along-strike depth ratio is 0.725–1.0, with adjacent steps ≤ 354 m.
  - The realized segments are B3W 23.5–34.7°N and B10 −34.7 to −12.3°. There are no rings, and the ordinary trenches run
    6,408–7,992 m.
  - The marine mean stays 3,834 m, and the ACC section ratio is 1.0.
  - **Consequences.**
    - The abyssal-plain re-solve is **+996 m** (v7 +390 m), so the plain sits about 5,250 m deep. v7's island rings and
      constant-depth B7 supplied about 434 m of the authored mean; the R115 trenches supply about 89 m.
    - 69% of the L4 ocean area changes depth; friction changes by more than 10% on 167,840 solver cells, and the ACC gate
      column by +2.9%.
    - **The coupled climate replay (PENDING, R115-1) therefore matters ocean-wide**, not only near the trenches.
  - **Held for diagnosis before the author is asked:**
    - the WALL LOCK (ADQ-B2-T7): 344 of v7's 2,018 lock cells at exactly 610 m were shelves deepened by the B7 rings, and they
      return to about 45 m without them;
    - the polar partition finds 13 seas, not v7's 14;
    - B3W's ordinary continuation runs into a strait near 45°N.

    These go back to the designer, and the tracked T0 generation waits for them.
- **Reef widths (R116-3)** (`SPEC_reef_width_v1.md` 5076d2ac…, model `b2_reef_width_v1.py`, table `reef_width_table_v1.json`):
  - The model [PROPOSED] is W = floor + (max − floor)·S, with S = warmth^0.35 · shallowness^0.35 · size^0.30.
  - The maxima are 4 / 10 / 18 km (authored). The floors [PROPOSED] are 0.3 / 1.5 / 3.0 km.
  - The scales: warmth 18→24 °C (rule A's SST); depth 2,500→40 m (provisional, the 65 km bed); island area 10→10⁶ km².
  - It covers 135 islands. Median widths: Farhold 13.9 km (barrier), Solis 3.8 km (fringing with mixed runs to 6–9 km),
    Fain 3.2, Eversummer 2.9, Kyvan 2.3.
  - Author plate: `B2_reef_width_AUTHOR_v1.png`.
  - The R-8 follow-up: the Solis barrier length does not depend on the wind (rationed). Recommended: the p2c wind with the v2
    union.
  - A defect in the reef ledger v2: 9 gazetteer ids span several bodies, so the keys must include sheet + body.
- **The fjord sill (R116-4).** On the Norway ETOPO window, the sills of seven fjords measure 100–184 m (median 119 m), and basin
  depth is 3.4–7.4 × the sill.
  - The contracts C-FJORD-SILL-LP-FJ1/FJ2-MOUTH are bound provisionally to the smoke mouths, until b2's ledger exists.
  - The band [PROPOSED] is 100–190 m, default 170 m.
- **Tile engine v3** (`b1_preflight_v3.py` f22f570f…; runbook `RUNBOOK_bathymetry_preflight_v2.md` 44bdfc88…; 18 pins OK):
  - The far field and distances are read from a global pre-pass by absolute 2 km index, and features come from global
    position-keyed lists. Locks are masked exactly. The E-W halo is physical (50 km / cos φ).
  - Smoke: all 8 cases PASS, meaning replay, halo ×1.5, pre-pass domain +300 km and lock delta exactly 0. C1, C4, C5 and C6
    also pass on the tracked b1 map. The 3 × 3 test is tiled and half-shifted bit-exact against the monolith, at 0°N and 69°N.
  - The tracked b1 2 km map fits the adapter.
  - Planning (synthetic): 914 ocean tiles and 4,714 Mpx per set. One process takes about 3.4 h (worst), or 6.7 h with a full
    replay. With two heavy processes, a real set is about 10–19 h of wall time, using the unmeasured ×3–5 multiplier. Disk:
    plan 100–150 GB per real set.
  - **Runbook v2 is now executing (a Sonnet runner, scratch only).** An independent check follows.
- *Process notes:* one `sed -i` edit and some heredoc patch edits, all on the designer's own files; one 2 GB design copy deleted
  (its provenance is kept).

"""
edits.append((A, "\n## 5. Successes", "\n" + f91 + "## 5. Successes"))
Q = "AUTHOR_DECISION_QUEUE.md"
anchor = "### S12, batch 30 (2026-10-02, LP's FJORD MOUTHS"
batch = ("### S12, batch 31 (2026-10-02, THE REEF WIDTHS, THE FJORD SILLS, THE REFERENCE DOWNLOADS; audit F91): plates "
"`Review/overlays and ai output/S12_bathymetry_T0_reefs/`. For your information (no question): with the island rings gone (R115-1) the open-ocean "
"floor settles about 600 m deeper than before (≈ 5,250 m) to keep your 3,834 m mean, since the rings had been holding about 434 m of it; and the "
"friction the ocean model reads changes across most of the ocean, so the pending climate replay matters ocean-wide. The trench plates "
"(`P-T1`…`P-T6`, `P-T3_AUTHOR_b3_west_kethara`) show the rebuilt deeps; one more trench question (the northern sea walls) follows once it is "
"diagnosed.\n\n"
"| ID | question | options (recommended first) | doc |\n|---|---|---|---|\n"
"| ADQ-185 | **The reef-width model** (R116-3; plate `B2_reef_width_AUTHOR_v1.png`). Width = a floor plus the rest of the way to your maximum (4 / 10 / 18 km), "
"scaled by warmth (18→24 °C), shallowness (2,500→40 m) and island size (10→1,000,000 km²), with warmth and shallowness weighted a little more than "
"size. Result: Farhold's barrier islands are widest (median ~14 km, Mon Alar 17 km), the Solis mixed runs 6–9 km, the fringing chains 2–4 km, and "
"Kyvan's cooler islands the narrowest (~1–3 km). | (a) as proposed — floors 0.3 / 1.5 / 3.0 km (fringing / mixed / barrier); the mixed type's "
"barrier segments only on the ranked Solis runs; each scale reaching its maximum at Cëaroi's own warmest, shallowest, largest — *recommended*; "
"(b) adjust (say which floors, or which factor should count more) | F91 |\n"
"| ADQ-186 | **How deep the underwater sills at LP's two new fjord mouths are** (R116-4; plate `B2_fjord_sill_norway_v1.png`). Measured on seven "
"Norwegian fjords: sills 100–184 m deep (median ~120 m), with the fjord basins 3.4–7.4× deeper than their sills. | (a) 170 m, within a 100–190 m "
"band — *recommended* (LP's fjords are far larger than Norway's, so the deeper end); (b) ~120 m, the Norwegian median; (c) another depth | F91 |\n"
"| ADQ-187 | **May the agents download the reference sea-floor windows?** The marine calibration uses small ETOPO subsets fetched over OPeNDAP "
"(no install; the method R85 allowed for the land references): 24 windows, about 430 MB in all, now including Belize and New Caledonia for the "
"reefs. Nothing has been downloaded; the handoff requires your yes. | (a) yes, fetch the catalogued windows — *recommended*; (b) no — calibrate "
"from the windows already in the project only | F91 |\n\n")
t = rd(Q); assert t.count(anchor) == 1
edits.append((Q, anchor, batch + anchor))
H = "CEAROI_S12_HANDOFF_BATHYMETRY_MEDIUM_2026-10-01.md"
h_old = "and the ledger carries `bathymetry_interface.fjord_mouth_sills`.\n"
h_new = h_old + ("\n- **2026-10-02 — Worker B1's design items 1–5 delivered (F91):** the T0 producer (bed v9; its tracked run waits for the "
"wall-lock diagnosis and its author question), the reef-width model (ADQ-185), the fjord sill (ADQ-186), tile engine v3 + "
"`worker_B2/RUNBOOK_bathymetry_preflight_v2.md` (RUNNING, Sonnet; this answers §5.1–5.2 when it and its check pass). Downloads of "
"reference windows wait for ADQ-187. B-2's tile engine is `worker_B2/b1_preflight_v3.py`.\n")
edits.append((H, h_old, h_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "batch 30 (ADQ-183 width, ADQ-184 FJ2 site).**"
m_new = m_old + (" **F91: T0 (bed v9), reef widths, fjord sill, tile engine v3 designed; pre-flight v2 running; batch 31 (ADQ-185…187).**")
edits.append((M, m_old, m_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor count {n} in {f}: {old[:60]!r}"
    texts[f] = t.replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
