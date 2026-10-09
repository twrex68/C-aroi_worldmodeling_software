#!/usr/bin/env python3
"""
c1_set_aside_register_v1.py -- the SET-ASIDE REGISTER (author, 2026-09-23: "Preserve every generation, its exact source
and its reasoning"). Every rf1 folder renamed aside by a retry loop (<gen>_FAILED_aN, <gen>_NOPROV_aN) is listed with:
the generation it was an attempt at, why it was set aside, the RUN_LEDGER run(s) of that generation (command, authority,
why, per-attempt return codes), whether the kept generation exists with PROVENANCE, and -- for NOPROV folders -- the
array-by-array comparison with the kept tracked re-run. Folders are never touched. Rewrites
registry/SET_ASIDE_REGISTER.json (a derived index; re-running reproduces it).
"""
import json
import re
from datetime import datetime
from pathlib import Path

import numpy as np

import cearoi_provenance_v1 as PV

RF = PV.MOD / "intermediates/rf1"
OUT = PV.REGISTRY / "SET_ASIDE_REGISTER.json"


def main():
    led = [json.loads(l) for l in (PV.REGISTRY / "RUN_LEDGER.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    rows = []
    for p in sorted(RF.iterdir()):
        m = re.match(r"^(.*)_(FAILED|NOPROV)_a(\d+)$", p.name)
        if not p.is_dir() or not m:
            continue
        orig, kind, n = m.group(1), m.group(2), int(m.group(3))
        tag = orig.split("_20260", 1)[-1]
        runs = [dict(run_id=r.get("run_id"), time=r.get("time"), authority=r.get("authority"), why=r.get("why"),
                     command=r.get("command"), return_code=r.get("return_code"), wrapper_attempts=r.get("attempts"),
                     new=r.get("new"), provenance=r.get("provenance"))
                for r in led if any(orig.endswith(str(c)) or str(c) in (orig,) for c in (r.get("command") or []))
                or any(Path(str(x)).name == orig for x in (r.get("new") or []))
                or (tag and any(str(c).endswith(tag.split("_", 2)[-1]) for c in (r.get("command") or []))
                    and any(Path(str(x)).name.startswith(orig) for x in (r.get("new") or [])))]
        kept = RF / orig
        row = dict(folder=p.name, attempt_of=orig, kind=kind, attempt=n,
                   modified=datetime.fromtimestamp(p.stat().st_mtime).isoformat(timespec="seconds"),
                   files=[dict(name=f.name, bytes=f.stat().st_size) for f in sorted(p.iterdir()) if f.is_file()],
                   kept_generation=orig if kept.exists() else None,
                   kept_has_provenance=(kept / "PROVENANCE.json").exists(), ledger_runs=runs)
        if kind == "FAILED":
            row["reason"] = ("a failed attempt (host instability: native crash / MemoryError, see the ledger return codes); "
                             "renamed aside by the retry loop, never deleted; the kept generation is a later attempt")
        else:
            row["reason"] = ("COMPLETE producer output whose tracked-run wrapper crashed before writing PROVENANCE; set aside "
                             "and the generation re-run tracked")
            cmp = {}
            for f in p.glob("*.npz"):
                g = kept / f.name
                if g.exists():
                    a, b = np.load(f), np.load(g)
                    cmp[f.name] = dict(arrays=len(a.files), identical=[k for k in a.files if k in b.files
                                                                        and np.array_equal(a[k], b[k], equal_nan=True)].__len__())
            row["comparison_with_kept"] = cmp
        rows.append(row)
    OUT.write_text(json.dumps(dict(schema="cearoi-set-aside-register-v1", producer=Path(__file__).name,
                                   written=datetime.now().isoformat(timespec="seconds"),
                                   authority="R73-1; author 2026-09-23 'Preserve every generation, its exact source and its reasoning'",
                                   rule="set-aside folders are evidence; never deleted without an explicit author decision",
                                   folders=rows), indent=1, ensure_ascii=False), encoding="utf-8")
    for r in rows:
        extra = f" | {r['comparison_with_kept']}" if r["kind"] == "NOPROV" else ""
        print(f"  {r['folder']:62s} kept={bool(r['kept_generation'])} prov={r['kept_has_provenance']} "
              f"ledger_runs={len(r['ledger_runs'])}{extra}")
    print(f"{len(rows)} set-aside folders -> {PV.rel(OUT)}")


if __name__ == "__main__":
    main()
