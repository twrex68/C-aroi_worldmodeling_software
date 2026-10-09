"""agent_F: the per-sheet island-contract table (compact markdown) and the split, from a v18 field's uplift table; plus the
change summary against the flag-off field (cmp json). Untracked scratch.

    python island_tables.py <field dir> <slug> [<cmp json>] > out.md
"""
import json
import sys
from collections import Counter
from pathlib import Path

d, slug = Path(sys.argv[1]), sys.argv[2]
t = json.loads((d / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))
ic = t["uplands_v9"]["island_contract_v18"]
L = ic["list"]
print(f"### {slug}: island contract v18 ({d.name})\n")
print(f"matching: {ic['matched']}/{ic['inventory_rows']} inventory rows matched on {ic['part']} (partition_same {ic['partition_same']}); "
      f"fallback matches {len(ic['matched_by_fallback'])}; unmatched rows {len(ic['unmatched_inventory_rows'])}; unmatched partition bodies {len(ic['unmatched_partition_bodies'])}; "
      f"excluded {ic['excluded']}; contract bodies {ic['contract_bodies']}, built {ic['built']}, skipped {ic['skipped']}\n")
if ic["lake_islands"]:
    print("lake islands (v17 treatment kept): " + "; ".join(f"body {r['body']} {r['area_km2']:.0f} km2 lake {r['lake_ids']} ring {r['ring_lake_share']}" for r in ic["lake_islands"]) + "\n")
print(f"texture count {ic['texture_count']} share {ic['texture_share']} area share {ic['texture_area_share']}; levels min/p50/max {ic['level_m_min_p50_max']}; "
      f"designed cover min/p50/max {ic['cover_designed_min_p50_max']}; large+massive by class {ic['large_massive_by_class']}; cells {ic['cells']}; "
      f"fjord cells taken {ic['took_fjord_cells']}; lone-cluster cells taken {ic['took_lone_cluster_cells']}\n")
v17 = {b: s_ for s_ in ic.get("v17_components_skipped", []) for b in s_["bodies"]}
print("| body | gazetteer | name | bin | km2 | class m | inv top m | level m | blocks (levels) | cover target | core designed | texture | cells | stamps px | fjord/lc taken | v17 |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for r in sorted(L, key=lambda r: -r["area_km2"]):
    tk = r["took_upland_cells"]
    print(f"| {r['body']} | {r['gazetteer_id'] or '-'} | {(r['name'] or '-').strip()} | {r['size_bin']} | {r['area_km2']:,.0f} | {r['plateau_class_m']:.0f} | {r['top_inventory_m']:.0f} | {r['level_m']:.0f} | "
          f"{r['blocks']}->{r['core_components']} ({'/'.join(f'{v:.0f}' for v in r['block_levels_m'])}) | {r['cover_target']:.2f} | {r['core_design_share']:.2f}{'*' if r['core_capped'] else ''} | {r['texture']} | "
          f"{r['cells']:,} | {r['stamp_px']:,} | {tk['fjord']:,}/{tk['lone_cluster']:,} | {v17.get(r['body'], {}).get('v17_status', '-')} |")
lv = Counter(int(r["plateau_class_m"]) for r in L)
print(f"\nby class: {dict(lv)}; over 3000 m: {sum(1 for r in L if r['level_m'] > 3000)}; above class: {sum(1 for r in L if r['level_m'] > r['plateau_class_m'])}; "
      f"exact at class: {sum(1 for r in L if abs(r['level_m'] - r['plateau_class_m']) < 0.05)}; capped cores: {sum(1 for r in L if r['core_capped'])}")
if len(sys.argv) > 3:
    c = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8"))
    print(f"\nchanged vs flag off: {c.get('changed_cells')} cells, in contract bodies {c.get('changed_in_contract_bodies')}, outside {c.get('changed_outside')}; "
          f"per array: {{{', '.join(f'{k}: {v.get('n_diff', 0)}' for k, v in c['per_key'].items())}}}")
