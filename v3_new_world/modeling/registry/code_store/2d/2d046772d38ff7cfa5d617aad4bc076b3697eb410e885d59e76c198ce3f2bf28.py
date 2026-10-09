"""record_e56.py -- session record entry 56 (the author's preservation instruction) and the audit it triggered."""
from pathlib import Path

P = Path(__file__).resolve().parents[4]
p = P / "CEAROI_S10_SESSION_RECORD_2026-09-22.md"
t = p.read_text(encoding="utf-8")
assert "entry 56" not in t
t = t.rstrip("\n") + """
- **Author, 2026-09-23 (entry 56):** *"Preserve every generation, its exact source and its reasoning"*. This restates
  R73-1. The pass-2 preservation audit it triggered found:
  - **62 scratchpad patchers, probes and record writers** existed only in the session scratchpad. They are copied,
    hash-verified, into `scripts/_s10_patchers/` (`archive_scratchpad_v1.py`, `PATCHER_MANIFEST.json`, README catalogue).
  - **The pass-2 experiment freezes and chain logs** were made outside the tracked wrapper. They get backfilled
    sidecars (`c1_provenance_backfill_pass2_v1.py`): exact overrides diffed against v16, the ruling, and the chain
    script and freeze tool hashed into the code store.
  - **`l8_routing_20260923_v15_p2a_kal_ushar` has no PROVENANCE** (the wrapper crashed after the producer, as with
    lever B Maris). It is re-run tracked and bit-compared. The lever-C chain's done-check now requires PROVENANCE.json.
  - **The climate loader's hash differs from freeze v16.** The cause is the FREEZE pointer re-point v15 → v16 after
    the freeze was cut. The v16-era text was reconstructed EXACTLY (sha 41a6682d…) and stored in the code store;
    this is erratum **E003**.
"""
p.write_text(t + "\n", encoding="utf-8")
print("ok")
