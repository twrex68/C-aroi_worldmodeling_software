import io, os, glob
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
regs = sorted(glob.glob("v3_new_world/modeling/registry/GENERATION_REGISTRY_2026092*_v*.md"), key=os.path.getmtime)
regname = os.path.basename(regs[-1]).replace(".md", ""); print("registry:", regname)
edits = []

A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
row = ("| **Sironia (`20260927_v1`, the FIRST sheet on driver v31 with the small-cell case)** | 23:55 (28 Sep)–06:22 (29 Sep); "
"Stage D 21,829 s (3 tiles in 3 groups, fresh: the sheet's mountains are one connected system, 12.3 M domain cells); cells "
"0.53 × 0.58 km, step 0.554 → the case ACTIVE with `split=pos;lo=4;rtex=1.0;acc=6` | **EIGHT of nine green: "
"`pass_route_proof` RED (16 of 18)** — recorded, not fixed (R104-5) | 1.9% / SI-1 0.0%, SI-1c 0.0%, SI-3 0.2%, SI-1b 4.1%, "
"SI-2b 3.0%, **SI-2a 20.6% (hills 21.9%)** / 0.2% (D27: no plateau hills) | 23 lones, 0 failures, 0 acted, 20 shape "
"findings exempt; 20 pass complexes (all shaped, 2 one-sided): 16 of 18 two-sided proven; complex 2 (7,444 px, y3003–3201 "
"x2552–2744) a 117 m back-climb, complex 18 (322 px) no route and no usable crest, the ramp raised nothing | alps 0.31 / "
"0.54 / 1.25 on the 49,003 alps-family cells (the small ranges only); the case's fitted bands on the three largest range "
"systems (415 k / 364 k / 215 k cells): 89–120 / 205–236 / 301–343 m at 2–6 / 6–15 / 15–40 km = **0.63–0.86 / 1.10–1.27 / "
"1.53–1.75 of the alps anchor** (ET 0.58 / 0.65 / 1.13) | 0.991 / 0.212 / **3.45** (axis share 0.383 — the strongest grid "
"combing yet, on near-isotropic 0.55 km cells) | **THE CASE WORKED ON THE RANGES (D30 closed on this sheet):** 9 components "
"would have floored at 0.2 (q 0.13–0.16: free p99 relief 24–29 km against 4.7 km envelopes); all took the split fit "
"(r_lo 0.08–0.10, r_hi 1.0, composite p99 = the envelope, near-base share ≤ 0.3%, hypsometry 0.37–0.42; the margins' "
"r_lo p50 0.095 on 1.80 M cells), the at-ceiling share 0.01%, the largest range dissected with no caps on crop 1; the "
"range mean 2,323 m (record 1,720); `acc` 6 km² on 9.40 M cells (the field's 12). **Part 2 on the hill kinds** (SI-1 hill "
"and valley 1.48 M cells, SI-1c rolling 1.15 M, SI-2a hill and valley 343 k; none in the fallback, r_g 0.71 / 1.29 / "
"1.95; the margin widened to 150 m on 85–88% of their cells; the v10 / v21 fit on the widened margin): plain 5-cell relief "
"p50 26 m (SI-1, smooth share 20%), 40 m (SI-1c, 9%), 38 m (SI-2a, 11%) — low, hummocky interiors; the parts near the ranges "
"(crops 2–3, uplands 40009 / 40001) read as dissected hill country; **but SI-2a is PINNED: 20.6% of its cells within 5 m of "
"the widened cap (e99 1.397 = the knee at tm + 1.4 × 150 m; the mean fit × 1.95 and the adj passes push the top back onto "
"the cap — the D28 mechanism on the widened margin; named D33)**. Regions on 6,077,950 cells; the island contract on 2 "
"bodies (0 kept plain); 16 plateau lones lowered; integrity: unresolved 10,959 km² (0.2% of land, 138 residual), the three "
"worst basins 2,370 / 2,064 / 2,643 km² intermountain, 40 gorges > 150 m (cut max 715 m); tile seams p95 30 m (land 89). "
"Tiles archived 06:22 (3), registry `" + regname + "` 06:25; plates `S12_rollout_v1/sironia_20260927_v1_review_crops.png`, "
"`sironia_v17_*`. **The rolled surface: `rf1/drainage_integrity_20260927_v1_sironia/sironia_elev_integrity.npy`, with the "
"exceptions recorded.** Maris followed at 06:25. |")
edits.append((A, "\n\n**F56 — Kethara's fjords:", "\n" + row + "\n\n**F56 — Kethara's fjords:"))

f59_old = "- **The rollout resumes 2026-09-29 00:0x on v31: Sironia, then Maris,"
f59_new = ("- *Sironia, the first full sheet on the case (07:40, 29 Sep; the F55 row):* part 1 did what the windows promised —\n"
"  9 floored components fitted by the split, 0.01% on the ceiling, the fine band 0.63–0.86 of Earth on the largest\n"
"  range systems, no caps. Part 2 did NOT hold on a hill region with real model relief: SI-2a (r_g 1.95, not in the\n"
"  fallback) took the v10 / v21 path on the widened 150 m margin and ended with 20.6% of its cells pinned on the widened\n"
"  cap (D33 — the D28 mechanism returns when the mean fit doubles the model's relief above a margin the knee then caps);\n"
"  SI-1 and SI-1c (r_g 0.7 / 1.3) came out unpinned but low (plain relief 26 / 40 m at 5 cells). *Fix path (with ADQ-135):*\n"
"  route every hill-kind group under the case through the symmetric fit about the mean (s = 1 / e99 on the widened\n"
"  margin, the mean kept exactly, no adj passes) — the KT-1 \"keep\" path generalised — together with the upstream margin\n"
"  fix; both are post-model on the region cells, so Sironia and Maris can be refit from their archived tiles in minutes\n"
"  of Stage D plus the later stages.\n"
"- **The rollout resumes 2026-09-29 00:0x on v31: Sironia, then Maris,")
edits.append((A, f59_old, f59_new))

d33 = """- **D33 — v31's hill-kind headroom pins a hill region that has real model relief (SI-2a on Sironia, 2026-09-29; audit
  F59 addendum).** Under the small-cell case a "hill and valley" region not in the v30 fallback (r_g 1.95) is fitted by
  v10's mean fit and v21's p99 fit on the margin widened to 150 m; the mean fit doubles the model's relief, the p99 fit
  compresses it to the knee, the adj passes push it back, and 20.6% of the region's cells end within 5 m of the widened
  cap (e99 1.397 = the knee) — D28's mechanism on the widened margin. SI-1 and SI-1c (r_g 0.7 / 1.3) escaped it but
  came out low (26 / 40 m at 5 cells). *Fix path:* the symmetric fit about the mean for every hill-kind group under the
  case (s = 1 / e99 on the widened margin, the mean kept, no adj passes), with the upstream margin fix of D31; a
  post-model change — Sironia and Maris refit from their archived tiles. **Open; recorded under R104-5; with ADQ-135.**

"""
edits.append((A, "\n## 7. Data and intermediates", "\n" + d33 + "## 7. Data and intermediates"))

Q = "AUTHOR_DECISION_QUEUE.md"
q_old = "the hummocky stand-in is what Sironia and Maris get tonight where a hill region's margin is tiny.*"
q_new = (q_old + " *Sironia rolled on v31 (06:22, 29 Sep): the RANGE case worked (no caps, the fine band 0.63–0.86 of Earth on the "
"largest systems, the ceiling gate green); the hill-region part left SI-1 / SI-1c low (26 / 40 m at 5 cells) and PINNED SI-2a "
"(20.6% of its cells on the widened cap — D33, the D28 mechanism returning on a region with real relief). So the ADQ-135 (a) "
"route now covers: the upstream margin (~150 m), the cones' skirts excluded, and the symmetric fit about the mean for every "
"hill-kind group; Sironia's and Maris's hill regions refit from their archived tiles (minutes of Stage D + the later stages).*")
edits.append((Q, q_old, q_new))

au_line = ("**Sironia `20260927_v1` DONE 06:22 (29 Sep), bookkeeping 06:25 (registry `" + regname + "`): eight of nine gates "
"green (2 of 18 passes unproven); the small-cell case ACTIVE (step 0.554) — the ranges fitted without caps (0.01% on the "
"ceiling, fine band 0.63–0.86 of Earth; D30 closed here), the hill regions low/hummocky and SI-2a pinned 20.6% on the "
"widened cap (D33, with ADQ-135); the rolled surface `rf1/drainage_integrity_20260927_v1_sironia/sironia_elev_integrity.npy`; "
"plates `S12_rollout_v1/sironia_20260927_v1_review_crops.png` (F55 row). Maris launched 06:25 (Stage D from 06:38: 8 tiles, "
"one giant group tile of ~37 M cells — a day's run).**")
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_anchor = "     **THE ORDER FROM HERE:** AU finishes on v30 →"
edits.append((Hf, h_anchor, "     " + au_line + "\n" + h_anchor))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_anchor = "a waiter archiving and registering each, stopping at the first failure.**"
edits.append((M, m_anchor, m_anchor + " " + au_line))
G = "AGENTS.md"
g_anchor = "bit-exact); a waiter archives and registers each and stops at the first failure.**"
gadd = (" **Sironia DONE 06:22 (29 Sep): eight of nine green; the case\n"
"     worked on the ranges (no caps, D30 closed there), the hill regions low and SI-2a pinned on the widened cap (D33, with\n"
"     ADQ-135); Maris running from 06:25 (a ~37 M-cell group tile, about a day).**")
edits.append((G, g_anchor, g_anchor + gadd))

texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor not unique in {f}: {old[:60]!r}"
for f, old, new in edits:
    texts[f] = texts[f].replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
