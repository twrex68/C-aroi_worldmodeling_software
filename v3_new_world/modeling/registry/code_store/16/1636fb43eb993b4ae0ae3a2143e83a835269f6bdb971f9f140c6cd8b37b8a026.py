"""Agent M scratch: the kept-plain lists of the candidate and of the scratch Stage C runs, per sheet."""
import json
import sys
from pathlib import Path

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
S = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\agent_M\stageC")
CAND = {"karas_guran": "uplift_field_20260929_v1_karas_guran", "kethara": "uplift_field_20260927_v1_kethara", "kal_torith": "uplift_field_20260927_v1_kal_torith"}
FOCUS = {"karas_guran": 68, "kethara": 37, "kal_torith": 56}
slug = sys.argv[1]
runs = [("candidate", RF / CAND[slug])] + [(p.name, p) for p in sorted(S.glob(f"*_{slug}")) if (p / f"{slug}_uplift_table.json").exists()]
for lab, d in runs:
    ic = json.loads((d / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))["uplands_v9"]["island_contract_v18"]
    pk = ic["plain_kept"]
    print(f"{lab}: N {pk['contract_bodies_before']} target {pk['target']} pool {pk['pool']} kept {[(e['body'], e['gazetteer_id'], e['size_bin'], e['texture'], e['draw']) for e in pk['list']]}")
    print("    strata", {k: (v['pool'], v['kept']) for k, v in pk["strata"].items()})
    f = FOCUS[slug]
    built = [r for r in ic["list"] if r["body"] == f]
    plain = [e for e in pk["list"] if e["body"] == f]
    out = [e for e in pk["not_in_pool"] if e["body"] == f]
    print(f"    body {f}: " + ("CONTRACT level %.1f class %s bin %s" % (built[0]["level_m"], built[0]["plateau_class_m"], built[0]["size_bin"]) if built else
                               ("PLAIN (v17 recipe)" if plain else ("not in pool: " + out[0]["why"] if out else "not a contract body"))))
    if "pin_v22" in pk:
        print("    pin_v22", {k: v for k, v in pk["pin_v22"].items() if k != "source"})
