"""Bind connected recomposition to earlier used source/connection identities.
REUSE CHECK: F118 existing complete-branch candidate search and recorded
composition receipts. No coordinate noise, warp, alternate generator or
changed contact objective. Defaults preserve all existing arrangements.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v118.py').read_text(encoding='utf-8');start=old.index('def compose_earth_branch_units(');end=old.index('\ndef prepare_earth_target_neighbourhoods',start);part=old[start:end]
def change(a,b):
 global part
 assert part.count(a)==1,a;part=part.replace(a,b,1)
change('context_collar_cells=48, observed_contexts=False):','context_collar_cells=48, observed_contexts=False, prior_compositions=None):')
change('    occupied={(0,0):-1};', '''    # ALL terrain subclasses need6-12 qualified GIS references and final
    # morphology/no-copy comparison. Changing a seed string alone does not
    # vary this constrained search. Bind prior source/confluence identities
    # explicitly; a different hierarchy is necessary, not a novelty score.
    used_roots=set();used_connections=set()
    if prior_compositions is not None:
        if not observed_contexts or not branch_replacement or not isinstance(prior_compositions,list):raise ValueError('Composition history requires observed replacement mode')
        for prior in prior_compositions:
            prior_units={u['unit_id']:u for u in prior['units']}
            for u in prior['units']:
                if u['parent_unit']<0:used_roots.add((u['reference_id'],u['source_label']))
                else:
                    parent=prior_units[u['parent_unit']]
                    used_connections.add((u['reference_id'],u['source_label'],parent['reference_id'],u['parent_source_index'],u['quarter_turn']))
    occupied={(0,0):-1};''')
change("        for feature in ranked:\n            yy,xx=", "        for feature in ranked:\n            if not units and (bank['id'],int(feature['label'])) in used_roots:continue\n            yy,xx=")
change('                    for parent in parents:\n                        evaluated+=1', '''                    for parent in parents:
                        if parent is not None and (bank['id'],int(feature['label']),parent['reference_id'],int(parent['attachment_source_index']),quarter) in used_connections:continue
                        evaluated+=1''')
change("    return dict(coordinates_yx=points,", "    if prior_compositions is not None:extra['prior_arrangements_checked']=len(prior_compositions);extra['root_and_attachment_identities_not_repeated']=True\n    return dict(coordinates_yx=points,")
text=old[:start]+part+old[end:];ast.parse(text)
fa=lambda t:{n.name:ast.dump(n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
a,b=fa(old),fa(text);assert all(v==b[k] for k,v in a.items() if k!='compose_earth_branch_units')
dest=p/'l3_plains_stage_v119.py';assert not dest.exists();dest.write_text(text,encoding='utf-8');print(dest)
