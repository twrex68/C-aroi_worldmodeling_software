"""Agent M scratch: confirm an archived Stage D work folder holds the candidate's tiles (meta == the report's tile ledger)."""
import glob
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates")
CASES = [("karas_guran", "mountain_lem_20260929_v1_karas_guran", "_work_rollout_karas_guran/karas_guran"),
         ("kethara", "mountain_lem_20260929_r1_kethara", "_work_refit_kethara/kethara"),
         ("kal_torith", "mountain_lem_20260929_r1_kal_torith", "_work_refit_kal_torith/kal_torith")]
man = json.loads((ROOT / "archive_s12_20260925" / "MANIFEST.json").read_text(encoding="utf-8"))["files"]
for slug, lem, wk in CASES:
    rep = json.loads((ROOT / "rf1" / lem / "report.json").read_text(encoding="utf-8"))
    led = {int(t["tile"]): t for t in rep["tile_ledger"]}
    d = ROOT / "archive_s12_20260925" / wk
    files = sorted(glob.glob(str(d / "tile_*.npz")))
    full = [f for f in files if Path(f).stem.count("_") == 1]
    other = [Path(f).name for f in files if Path(f).stem.count("_") != 1]
    ok = bad = 0; man_ok = man_bad = 0
    for f in full:
        ti = int(Path(f).stem.split("_")[1])
        with np.load(f) as z:
            m = json.loads(str(z["meta"]))
            bb = [int(v) for v in z["bbox"]]
        L = led.get(ti)
        same = L is not None and all(L.get(k) == m.get(k) for k in m) and bb == list(L["bbox"])
        ok += same; bad += (not same)
        key = f"{wk}/{Path(f).name}"
        if key in man:
            h = hashlib.sha256(Path(f).read_bytes()).hexdigest()
            man_ok += (h == man[key]["sha256"]); man_bad += (h != man[key]["sha256"])
    print(f"{slug}: {wk}: {len(full)} tile checkpoints (ledger {len(led)} tiles); meta == ledger: {ok}, differ: {bad}; "
          f"sha256 == archive MANIFEST: {man_ok}, differ: {man_bad}; other files: {other}")
