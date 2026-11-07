"""Observed context is not a mandatory all-known rectangular collar.
Reuse F117 same branch/contact/gradient equations. Selected branch nodes
remain fully observed, with derivative support; unavailable context remains
explicit and never expands an author-approved source footprint.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v117.py').read_text(encoding='utf-8');text=old
needle="                if branch_replacement:\n                    low=all_points.min(axis=0)-context_collar_cells;high=all_points.max(axis=0)+context_collar_cells+1"
assert text.count(needle)==1;text=text.replace(needle,needle.replace('if branch_replacement:','if branch_replacement and not observed_contexts:'),1)
needle="            if min(a,c)<0 or b>h or d>w or not banks[unit['bank_index']]['author_eligible' if observed_contexts else 'eligible'][a:b,c:d].all():raise ValueError('Incomplete approved whole-landform context')"
assert text.count(needle)==1;text=text.replace(needle,"""            if observed_contexts:
                # The collar is requested read context, not a license to
                # discard observed valleys because a numerical rectangle
                # crosses a source exclusion. Graph nodes are checked below.
                a,c=max(0,a),max(0,c);b,d=min(h,b),min(w,d)
            elif min(a,c)<0 or b>h or d>w or not banks[unit['bank_index']]['eligible'][a:b,c:d].all():raise ValueError('Incomplete approved whole-landform context')""",1)
functions=lambda t:{n.name:ast.dump(n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
a,b=functions(old),functions(text);assert all(v==b[k] for k,v in a.items() if k not in ('compose_earth_branch_units','prepare_earth_branch_field'))
dest=p/'l3_plains_stage_v118.py';assert not dest.exists();dest.write_text(text,encoding='utf-8');print(dest)
