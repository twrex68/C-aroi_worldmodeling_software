"""recover_loader_v16_state.py -- reconstruct the EXACT cearoi_climate_loader_v1.py that production freeze v16 hashed
(sha256 41a6682d...). Freeze v16 was cut while the loader's FREEZE pointer still named v15; the pointer was re-pointed
to v16 immediately after (session transcript, 2026-09-23T05:11:32Z). Reverting that one line must reproduce the v16
hash exactly; if it does, the recovered text is stored content-addressed in registry/code_store. Nothing else is edited."""
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cearoi_provenance_v1 as PV

SCR = Path(__file__).resolve().parents[1]
V16_SHA = "41a6682dc07b7b598fa1cc6c4ac1854bcff7939c042449f83aa77a73cd8bc313"
NEW = 'FREEZE = RF / "climate_stage_freeze_20260922_v16.json"  # v16 (R72 M0): v15 + thermal_core + lag_seed_air2d + R71 code closure; v15 and earlier kept'
OLD = 'FREEZE = RF / "climate_stage_freeze_20260922_v15.json"  # v15: R71-2 adopted baseline (lag + highs, no upwelling, + precip/koppen); v8, v7, v6, v5 kept'
cur = (SCR / "cearoi_climate_loader_v1.py").read_bytes()
assert cur.count(NEW.encode()) == 1
rec = cur.replace(NEW.encode(), OLD.encode())
h = hashlib.sha256(rec).hexdigest()
print("reconstructed", h[:16], len(rec), "| v16 recorded", V16_SHA[:16], "| MATCH" if h == V16_SHA else "| NO MATCH")
if h == V16_SHA:
    dst = PV.CODE_STORE / h[:2] / f"{h}.py"
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(rec)
    print("stored", PV.rel(dst))
    cs = hashlib.sha256(cur).hexdigest()
    d2 = PV.CODE_STORE / cs[:2] / f"{cs}.py"
    print("current version in code store:", d2.exists())
