"""Agent M scratch: pin B for Kal Torith = the candidate's kept-plain set + KAL_TORITH-ISL-019 (the rule's own decision for
the newly eligible island under inventory v3: kept plain, draw 0.003314, the lowest of small/low)."""
import json
from pathlib import Path

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
S = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\agent_M")
cand = json.loads((RF / "uplift_field_20260927_v1_kal_torith" / "kal_torith_uplift_table.json").read_text(encoding="utf-8"))
rule = json.loads((S / "stageC" / "rule_v21_inv3_kal_torith" / "kal_torith_uplift_table.json").read_text(encoding="utf-8"))
ck = cand["uplands_v9"]["island_contract_v18"]["plain_kept"]["list"]
rk = rule["uplands_v9"]["island_contract_v18"]["plain_kept"]["list"]
add = [e for e in rk if e["gazetteer_id"] == "KAL_TORITH-ISL-019" and e["body"] == 56]
assert len(add) == 1
rows = [dict(body=e["body"], gazetteer_id=e["gazetteer_id"], px=e["px"], source="candidate uplift_field_20260927_v1_kal_torith") for e in ck]
rows += [dict(body=e["body"], gazetteer_id=e["gazetteer_id"], px=e["px"], source="the v20 rule under inventory v3 (rule_v21_inv3_kal_torith): kept plain") for e in add]
out = S / "pins" / "kal_torith_pin_b_candidate_plus_kt019.json"
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps({"kal_torith": rows, "note": "pin B: the candidate's kept-plain set + KAL_TORITH-ISL-019 as the rule keeps it (R108-4)"}, indent=1), encoding="utf-8")
print(out, [(r["body"], r["gazetteer_id"], r["px"]) for r in rows])
