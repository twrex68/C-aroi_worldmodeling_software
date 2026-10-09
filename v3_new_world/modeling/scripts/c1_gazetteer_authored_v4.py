"""c1_gazetteer_authored_v4.py -- the island gazetteer v4 = v3 with the group "Eversummser Islands" renamed "Eversummer Islands"
(R108-3, 2026-10-01: the author, "Eversummer is correct"). Nothing else changes; each renamed island carries a group_history
entry; named_groups is re-keyed. v3 stays as the record (the round-1 CSV and R41 keep the original spelling as history).
"""
import json
import sys
from datetime import date
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SRC = RF / "island_gazetteer_authored_v3.json"
DST = RF / "island_gazetteer_authored_v4.json"
OLD, NEW = "Eversummser Islands", "Eversummer Islands"
AUTH = "R108-3 (author 2026-10-01): 'Eversummer is correct'"


def main():
    if DST.exists():
        raise SystemExit(f"REFUSED: {DST} exists")
    g = json.loads(SRC.read_text(encoding="utf-8"))
    n = 0
    for it in g["islands"]:
        if it.get("group") == OLD:
            it["group"] = NEW
            it.setdefault("group_history", []).append(dict(was=OLD, now=NEW, authority=AUTH))
            n += 1
    ng = g.get("named_groups")
    if isinstance(ng, dict) and OLD in ng:
        g["named_groups"] = {(NEW if k == OLD else k): v for k, v in ng.items()}
    left = json.dumps(g, ensure_ascii=False).count("Eversummser")
    g.update(version="v4", supersedes="island_gazetteer_authored_v3.json", date=str(date.today()),
             v4_change=dict(rename={OLD: NEW}, islands_renamed=n, authority=AUTH, remaining_old_spelling_in_history=left))
    DST.write_text(json.dumps(g, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"renamed {n} islands; '{OLD}' left only in group_history: {left}")


if __name__ == "__main__":
    sys.exit(main())
