import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f93 = """**F93 — The pre-flight v2, tile engine v3: RUN, every step PASS (a Sonnet runner, 2026-10-02 09:05–09:33, on the TRACKED b1
master and map; `worker_B2/run_v2/`, runbook 44bdfc88…, 18 pins OK before and after). An independent Sonnet checker (§14) is
verifying it.** This answers F87's tiling findings (handoff §5.1–5.2), pending the check.

| step | result |
|---|---|
| R-S | the sampler, adapter and layout self-tests pass; the tracked map fits the adapter |
| R-3 | census at the physical 50 km halo: 914 ocean tiles (868 ≥ 10%, 700 ≥ 50%), 4,714 Mpx per set |
| R-4 | all 8 cases at full size: replay bit-exact; halo × 1.5 core identical; pre-pass domain +300 km identical; lock delta exactly 0; 0 protected cells changed; wet stays wet. Cost 2.24–2.63 s per Mpx; peak ≤ 4.07 GB |
| R-5 | the 3 × 3 block, tiled and half-shifted, is bit-exact against the monolith at −2.8° and at 69°N |
| R-6 | enclosed waters on the tracked map: the same four classifications as on the prototype |
| R-7 | the global pre-pass over 3 full-width bands: 82–113 s per band, peak 9.9 GB, giving an upper bound of 41–56 min globally |
| R-10 | 4 of 4 cross-process replays EQUAL |

- *Coverage, as it came:*
  - carve is exercised by C1, C2, C3 and C4; fans also by C1p; protected cells by C1, C4, C6 and C1p;
  - C6 (the Kethara fjord) has no carve and no fan;
  - C5 and C2p are ocean-only.

  The pilots (B-5) must cover the remaining combinations.
- *Planning (synthetic operators):* one process takes about 3.25–3.45 h per set (6.9 h with a full replay); two processes take
  about 1.7 h (3.5 h with a replay). Compressed disk is 33 GB per set. With the unmeasured ×3–5 real-recipe multiplier, two
  processes take about 10–17 h per set with a replay. The global pre-pass runs once per input set, in ≤ 1 h.
- *Runner deviations (recorded):*
  - per-step logs were written in `run_v2/`;
  - a foreground `until grep; sleep` wait was used besides Monitor;
  - the full hash of one rerun file was not copied (the checker recomputes it);
  - the R-S fixture is 2.6 MB, not ~80 MB.

"""
edits.append((A, "\n## 5. Successes", "\n" + f93 + "## 5. Successes"))
H = "CEAROI_S12_HANDOFF_BATHYMETRY_MEDIUM_2026-10-01.md"
h_old = "**The tracked T0 generation waits for ADQ-188/189.**\n"
h_new = h_old + ("\n- **2026-10-02 09:33 — tile engine v3 PASSES its pre-flight on the tracked b1 map (F93)**: replay, halo sufficiency, pre-pass "
"domain independence, exact locks and shifted tiling all bit-exact; independent check running. When it confirms, §5.1–5.2 are CLOSED and B-2 is "
"done on b1 (rerun R-3/R-4 C4,C5/R-6/R-7 on b2 when it lands). Planning: ~3.5 h per synthetic set on two processes with replay; real recipes "
"×3–5 (to measure in B-5); 33 GB compressed per synthetic set.\n")
edits.append((H, h_old, h_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor count {n} in {f}: {old[:60]!r}"
    texts[f] = t.replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
