import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
R = "AUTHOR_RULINGS_2026-09-29_R106.md"
r_old = "## What stays open"
r_new = ("## R106-5 — Maris runs at the coarser-axis isotropic resample (0.63 km)\n\n"
"> *\"lets do that and run the .63 isotropic\"* (the author, 2026-09-29 ~15:00, on the integrator's report that Maris's giant\n"
"> group tile — about 90 M model cells under the driver's finer-axis resample of its 0.26 × 0.63 km cells — had run 8.5 h\n"
"> without its first 50-step checkpoint, a ~4-day run; the coarser-axis mode gives 0.63 km isotropic, still finer than Kal\n"
"> Torith, in about a day, and the driver's own note says the coarser axis is the physical resolution anyway)\n\n"
"Maris's v31 rollout run (Stage D from 06:38, driver v31, `--iso-mode fine`) is STOPPED and superseded before it produced a\n"
"generation (no Stage D folder was written; its Stage C field `uplift_field_20260927_v1_maris` stands and is reused). Maris\n"
"rolls once, on chain v3m (chain v3 + the `ROLLOUT_ISO` override, a separate file because v3 was in use by running chains)\n"
"with `--iso-mode coarse`: driver v32 (the hill headroom), the small-cell case, the seam grade v3, then Stages E … the plates\n"
"— tag `20260929_v1`, log `logs/rollout_maris_20260929_v1.log`, work `<scratchpad>/_work_rollout_maris_c`. R93-4's\n"
"\"maximum native detail\" stands for every other sheet (the finer-axis resample); Maris is the one exception, recorded here.\n\n"
"## What stays open")
edits.append((R, r_old, r_new))
G = "AGENTS.md"
g_old = "     tiles (only the changed tiles re-run) — the compute is kept.**"
g_add = (" **R106-5 (15:0x): Maris's v31 run stopped (8.5 h, no checkpoint on a ~90 M-cell tile) and rerun ONCE on chain\n"
"     v3m at `--iso-mode coarse` (0.63 km isotropic; driver v32 + the case + seam v3) by the author's word. Seam v3 checked\n"
"     and ROLLING (audit F63; ADQ-138 asks about small plateaus losing their top); the four remaining sheets' Stage C+D\n"
"     (v32) run in order from 13:54, a continuation waiter takes each through the seam grade to the plates, a refit\n"
"     waiter then re-runs the six finished sheets from their archived tiles (`20260929_r1`).**")
edits.append((G, g_old, g_old + g_add))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "the seven finished sheets are refit from their archived tiles by a refit chain (the compute kept).**"
m_add = (" **Seam v3 rolls (F63; ADQ-137 range fronts exempt, ADQ-138 small plateaus). 13:54: Alturasia → Karas Guran → Kal Ushar → "
"Polnaria Stage C+D on v32 (stop-after-D), then the continuation (seam v3 → plates) per sheet, then the refits of the six "
"finished sheets (`20260929_r1`). R106-5 (15:0x): Maris's v31 run STOPPED and rerun on chain v3m at `--iso-mode coarse` "
"(0.63 km isotropic), tag `20260929_v1`.**")
edits.append((M, m_old, m_old + m_add))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **THE ORDER FROM HERE (R106-3):** Maris finishes on v31"
h_new = ("     **R106-5 (15:0x): MARIS's v31 run STOPPED (`taskkill /T` on its chain root 48892; 8.5 h on the ~90 M-cell finer-axis\n"
"     tile without a checkpoint; no Stage D folder was written) and RERUN ONCE on chain v3m (`c1_s12_rollout_v3m.sh` = v3 +\n"
"     `ROLLOUT_ISO`) with `--iso-mode coarse` (0.63 km isotropic) — driver v32 + the small-cell case + seam v3 → the plates, tag\n"
"     `20260929_v1`, the v1 field reused, work `_work_rollout_maris_c`, log `logs/rollout_maris_20260929_v1.log`, its own\n"
"     waiter archiving and registering it. Maris needs no refit afterwards.**\n" + h_old)
edits.append((Hf, h_old, h_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor not unique in {f}: {old[:60]!r}"
for f, old, new in edits:
    texts[f] = texts[f].replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
