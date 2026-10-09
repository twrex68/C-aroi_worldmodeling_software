import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f95 = """**F95 — Tile engine v3 CHECKED: every runner claim of F93 CONFIRMED (independent Sonnet checker, runbook §14 + X-1 / X-2,
2026-10-02; `<scratchpad>/checker_bathy_v2/`). THE F87 TILING FINDINGS ARE CLOSED (handoff §5.1–5.2).**
- *Confirmed with the checker's own code and reruns:*
  - the 18 pins, plus every tile `file_sha256` of the b1 master (1,012) and map (128) against their indexes;
  - the layout totals and the census (914 / 868 / 700; all 1,012 halos recomputed, 0 mismatches);
  - all eight cases: `core_sha256` equal across A, the replay, B (halo × 1.5) and C (the pre-pass domain), every field diff 0.0;
  - its own reruns of C6 and C4 EQUAL, with byte-identical pre-pass files;
  - the exact masking (C4: 2,104,821 protected cells, 0 differing);
  - both 3 × 3 blocks bit-exact in its own process;
  - the R-7 bands byte-identical on rerun;
  - the adapter equal to `f_land.npy` over whole tiles.
- *Notes kept for the pilots and planning:*
  - carve is exercised only in C1–C4 (C4 only 659 cells);
  - the Kethara fjord case C6 exercises no carve and no fan;
  - only C1, C1p, C4 and C6 test protected cells against a non-zero count;
  - C2p is 22% ocean with no carve, fan or protection; C5 is 100% ocean.

  **The B-5 pilots must exercise carve and fan at a fjord coast and protected cells beside active operators.**
- *Corrections to the planning figures:*
  - the global pre-pass upper bound is 41–56 min, not "≤ 36 min";
  - the 33.3 "GB" disk per synthetic set is GiB at the worst bytes per pixel (C4); at the median it is about 21 GiB;
  - R-7's peak, 9.93 GB, sits at its 10 GB budget.
- *One unexplained launch death:* the checker's first C6 launch from Git-Bash died (exit 127, no traceback). It was rerun once and
  exited 0, consistent with the host-crash rule.

"""
edits.append((A, "\n## 5. Successes", "\n" + f95 + "## 5. Successes"))
H = "CEAROI_S12_HANDOFF_BATHYMETRY_MEDIUM_2026-10-01.md"
h_old = "b2 = the stitch-library fix + the LP fjord mouths, a full recompute (Agent N designing; runbook to follow). b1 is the record.\n"
h_new = h_old + ("\n- **2026-10-02 — §5.1–5.2 CLOSED (F95):** the independent checker confirmed tile engine v3 on every count (own reruns of C4, C6, "
"both 3×3 blocks and the pre-pass bands, all bit-exact). Carry into B-5: the pilots must exercise carve + fan on a fjord coast and protected "
"cells beside active operators (C6 had none). Planning corrections: global pre-pass ≤ 56 min; synthetic disk 21–33 GiB per set. **With §5.3 "
"(F88) also closed, every pre-flight blocker in §5 is resolved; the remaining gates before real recipes are B-0 (bind b2) and the author's "
"answers on batches 30–31.**\n")
edits.append((H, h_old, h_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "b1 is the record; b2 (lib fix + LP mouths, full recompute) will be the base.**"
m_new = m_old + " **F95: tile engine v3 checked and confirmed — the pre-flight blockers are closed.**"
edits.append((M, m_old, m_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor count {n} in {f}: {old[:60]!r}"
    texts[f] = t.replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
