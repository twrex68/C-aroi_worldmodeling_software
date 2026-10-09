from pathlib import Path

ROOT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")

R72 = """

## R72-4: M1, the R71 replay (2026-09-23)

The author: *"m1"* (consolidation step M1).

**Built.** All numerics are unchanged.
- `scripts/c1_l5_winds_v7.py`: v6 plus `--tag`, `--freeze`/`--purpose`, and `--lag-entry`
  (default `lag_seed_air2d`).
- The scenario `releases/R71/scenario_r71_replay_v1.json`.
- The runner `scripts/c1_replay_r71_v1.py`. It uses per-stage experiment freezes
  `climate_stage_freeze_20260923_exp_replay_rp1_{1..6}` and compares array by array.

**Result: EXACT REPLAY.**
- All seven stages are **byte-identical** to the adopted R71 generations: winds, ocean, thermal
  core, coupling, air2d, L6, L7.
- That is 74/74 arrays, and every `.npz` SHA-256 equal.
- Compute is about 5.5 min. Report: `releases/R71/replay_rp1/REPLAY_REPORT.md`; derivation 40.
- The R71 release is reproducible with one command.
- Production is unchanged (freeze v16). The `*_rp1` generations are replay evidence.

**Host finding, reported to the author.**
- Replaying needed four attempts. The failures were:
  - an access violation during imports;
  - interpreter memory corruption mid-solve;
  - a `MemoryError` with 44 GB free;
  - a corrupted import.
- In isolation, a heavy scipy import crashes **3 of 30** fresh processes.
- The machine has an i9-14900F. Windows also logs `ntdll` crashes in system services and WHEA
  events.
- The suspect is Raptor Lake instability. **This is not proven; testing the hardware is the
  author's call.**
- The model is not at fault. The exact match rules out a silently corrupted result.
- **Standing practice until resolved:** retry faults, and re-run anything to be adopted until it
  matches bit-exactly.

**Debt noted** (derivation 40):
- The freeze tool v6 stamps override entries with a stale "D08" authority string. The fix is a
  v7 with `--authority`.
- The four direct-path reads remain (M2).
"""

LOG = """- **Author, 2026-09-23 (entry 32):** *"m1"* → R72-4.
  - Built winds v7 (interface-only), the replay scenario, and the runner `c1_replay_r71_v1.py`.
  - **The R71 chain replays byte-identically, all 7 stages** (74/74 arrays; derivation 40).
  - The host was found unstable: random Python crashes and memory corruption, on an i9-14900F.
    Four attempts were needed. All fault logs are kept in `releases/R71/replay_rp1/logs/`.
"""

p = ROOT / "AUTHOR_RULINGS_2026-09-23_R72.md"
s = p.read_text(encoding="utf-8")
assert "R72-4" not in s
p.write_text(s.rstrip("\n") + "\n" + R72, encoding="utf-8")

p = ROOT / "CEAROI_S10_SESSION_RECORD_2026-09-22.md"
s = p.read_text(encoding="utf-8")
assert "entry 32" not in s
p.write_text(s.rstrip("\n") + "\n" + LOG, encoding="utf-8")
print("appended R72-4 and entry 32")
