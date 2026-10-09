"""provenance_audit_pass2.py -- read-only: every rf1 entry created since 2026-09-23 12:00 -- does it carry PROVENANCE.json
(folders) / a RUN_LEDGER entry (files)? And what does each freeze JSON record about itself?"""
import json
from datetime import datetime
from pathlib import Path

MOD = Path(__file__).resolve().parents[2]
RF = MOD / "intermediates/rf1"
T0 = datetime(2026, 9, 23, 12, 0).timestamp()
led = (MOD / "registry/RUN_LEDGER.jsonl").read_text(encoding="utf-8")
no_prov, ok, files = [], 0, []
for p in sorted(RF.iterdir(), key=lambda x: x.stat().st_mtime):
    if p.stat().st_mtime < T0 or p.name.startswith("_ckpt_"):
        continue
    if p.is_dir():
        if (p / "PROVENANCE.json").exists():
            ok += 1
        else:
            no_prov.append(p.name)
    else:
        files.append((p.name, p.name in led))
print(f"folders with PROVENANCE: {ok}")
print(f"folders WITHOUT PROVENANCE ({len(no_prov)}):")
for n in no_prov:
    print("  ", n)
print(f"top-level files since 12:00 ({len(files)}):")
for n, inl in files:
    extra = ""
    if n.endswith(".json") and n.startswith("climate_stage_freeze"):
        d = json.loads((RF / n).read_text(encoding="utf-8"))
        extra = f" | id {d.get('id')} | authority {str(d.get('authority'))[:60]} | overrides {d.get('overrides') or d.get('rule', '')[:40] if isinstance(d.get('rule'), str) else d.get('overrides')}"
    print(f"   {'LEDGER' if inl else 'no-ledger'}  {n}{extra}")
