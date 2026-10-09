"""agent_F: append the plain-kept table to a v20 island table (markdown) and print the summary.

    python plain_tables.py <field dir> <slug> <md path>
"""
import json
import sys
from collections import Counter
from pathlib import Path

d, sl, md = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
t = json.loads((d / f"{sl}_uplift_table.json").read_text(encoding="utf-8"))["uplands_v9"]["island_contract_v18"]
pk = t["plain_kept"]
lines = [f"\n### plain kept (v17's island recipe): {pk['count']} of {pk['contract_bodies_before']} (share {pk['share_kept']}; target {pk['target']}; pool {pk['pool']})\n",
         "| body | gazetteer | name | bin | class m | texture | km2 | draw | v17 island cells |", "|---|---|---|---|---|---|---|---|---|"]
for e in pk["list"]:
    lines.append(f"| {e['body']} | {e['gazetteer_id'] or '-'} | {e['name'] or '-'} | {e['size_bin']} | {e['plateau_class_m']:.0f} | {e['texture']} | {e['area_km2']:,.0f} | {e['draw']:.3f} | {e['v17_island_cells']:,} |")
lines.append("\nnot in the pool: " + json.dumps(dict(Counter(x["why"] for x in pk["not_in_pool"]))))
lines.append("strata: " + json.dumps(pk["strata"]))
with open(md, "a", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print(sl, "contract after plain:", t["contract_bodies"], "built", t["built"], "texture", t["texture_count"], t["texture_share"], "levels", t["level_m_min_p50_max"], "taper", t.get("region_taper_v20"))
print("  plain by bin", dict(Counter(e["size_bin"] for e in pk["list"])), "by texture", dict(Counter(e["texture"] for e in pk["list"])))
print("  not in pool:", dict(Counter(x["why"] for x in pk["not_in_pool"])))
